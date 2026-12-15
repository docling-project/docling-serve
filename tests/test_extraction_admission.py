"""Offline extraction admission and durable HTTP response contracts."""

from copy import deepcopy
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from httpx import ASGITransport, AsyncClient

from docling.datamodel.extraction_options import ExtractionVlmOptions
from docling.datamodel.service import extraction_compat
from docling.datamodel.service.extraction_compat import (
    ACCEPT_EXTRACTION_VERSION_HEADER,
)
from docling.datamodel.service.responses import (
    DoclingTaskResult,
    PublicFailureInfo,
)
from docling.datamodel.service.tasks import TaskType
from docling_jobkit.datamodel.stored_outcome import (
    StoredFailureOutcome,
    StoredSuccessOutcome,
)
from docling_jobkit.datamodel.task import Task

from docling_serve.app import create_app
from docling_serve.orchestrator_factory import get_async_orchestrator
from docling_serve.policy import build_service_policy
from docling_serve.settings import (
    AsyncEngine,
    DoclingServeSettings,
    docling_serve_settings,
)

SCHEMA = {
    "type": "object",
    "properties": {"total": {"type": "number"}},
    "required": ["total"],
    "additionalProperties": False,
}
NATIVE = {"native_template": {"total": "number"}}


@pytest.fixture(autouse=True)
def _allow_native_template(monkeypatch):
    # Most tests here cover the model preflight with a native template; the
    # server default (disabled) has its own tests in test_extraction_policy.py.
    monkeypatch.setattr(
        docling_serve_settings, "allow_extraction_native_template", True
    )


@pytest.fixture(params=list(AsyncEngine), ids=lambda engine: engine.value)
def extraction_app(request, monkeypatch):
    # The app is built offline (no Redis, no Ray). The configured engine is
    # set for the requests, so every admission check runs once per engine.
    monkeypatch.setattr(docling_serve_settings, "eng_kind", AsyncEngine.LOCAL)
    monkeypatch.setattr(docling_serve_settings, "api_key", "stage10-key")
    orchestrator = SimpleNamespace(
        enqueue=AsyncMock(
            return_value=Task(task_id="extract", task_type=TaskType.EXTRACT)
        ),
        get_queue_position=AsyncMock(return_value=0),
    )
    app = create_app()
    app.dependency_overrides[get_async_orchestrator] = lambda: orchestrator
    monkeypatch.setattr(docling_serve_settings, "eng_kind", request.param)
    return app, orchestrator


@pytest.mark.parametrize(
    "preset", ["nuextract_2b", "nuextract_3", "granite_vision_4_1", "lift"]
)
def test_startup_validates_stable_default_without_target_or_extractor(preset):
    policy = build_service_policy(
        DoclingServeSettings(default_extraction_preset=preset)
    )
    assert policy.extraction_manager._get_extractor.cache_info().currsize == 0


def test_startup_resolves_operator_defined_default():
    custom = ExtractionVlmOptions.from_preset("nuextract_2b").model_copy(
        update={"scale": 1.25}
    )
    policy = build_service_policy(
        DoclingServeSettings(
            default_extraction_preset="server_model",
            allowed_extraction_presets=["server_model"],
            custom_extraction_presets={"server_model": custom.model_dump(mode="json")},
        )
    )

    assert policy.extraction_manager.resolve_extraction_model().scale == 1.25


@pytest.mark.parametrize(
    "settings, message",
    [
        ({"default_extraction_preset": "unknown"}, "not found"),
        ({"allowed_extraction_presets": []}, "not allowed"),
        ({"allowed_extraction_engines": []}, "not allowed"),
    ],
)
def test_startup_rejects_invalid_operator_default(settings, message):
    with pytest.raises(ValueError, match=message):
        build_service_policy(DoclingServeSettings(**settings))


def test_openapi_advertises_spec_mode_and_canonical_items():
    schema = create_app().openapi()
    models = schema["components"]["schemas"]
    request = models["ExtractSourcesRequest"]
    assert "extraction_spec" in request["required"]
    options = models["ExtractDocumentsOptions"]
    assert "target" not in options["properties"]
    assert "template" not in options["properties"]
    assert "output_mode" not in options["properties"]
    assert options["properties"]["extraction_output_mode"]["enum"] == [
        "prompt_only",
        "schema_constrained",
    ]
    assert options["properties"]["extraction_raw_text"]["enum"] == [
        "on_failure",
        "always",
    ]
    spec = models["ExtractionSpec"]["properties"]
    assert set(spec) == {"json_schema", "native_template", "instructions"}
    assert "ExtractionTemplate" not in models
    result = models["ExtractionDocumentResult"]
    assert set(result["required"]) == {
        "source_index",
        "source_uri",
        "filename",
        "status",
    }
    assert "items" in result["properties"] and "pages" not in result["properties"]
    item = models["ExtractionItem"]["properties"]
    assert item["scope"]["discriminator"]["propertyName"] == "kind"
    assert set(item["validation_status"]["enum"]) == {
        "not_requested",
        "not_run",
        "passed",
        "failed",
    }
    refs = schema["paths"]["/v1/result/{task_id}"]["get"]["responses"]["200"][
        "content"
    ]["application/json"]["schema"]["anyOf"]
    assert {"$ref": "#/components/schemas/ExtractDocumentResponse"} in refs


@pytest.mark.parametrize(
    "options, message",
    [
        ({"template": {}}, "extraction_spec"),
        ({"target": {}}, "requires json_schema or native_template"),
        ({"target": {**NATIVE, "unknown": True}}, "Extra inputs"),
        (
            {"target": {"template": {"format": "nuextract", "value": {}}}},
            "Extra inputs",
        ),
        ({"target": {"native_template": "total"}}, "valid dictionary"),
        ({"target": NATIVE, "grouping": "document"}, "Extra inputs"),
        ({"target": NATIVE, "output_mode": "prompt_only"}, "Extra inputs"),
        ({"target": NATIVE, "extraction_output_mode": "automatic"}, "Input should be"),
        (
            {"target": NATIVE, "extraction_preset": "granite_vision_4_1"},
            "native_template is not supported",
        ),
        (
            {
                "target": {"json_schema": SCHEMA, **NATIVE},
                "extraction_preset": "granite_vision_4_1",
            },
            "native_template is not supported",
        ),
        ({"target": NATIVE, "extraction_preset": "lift"}, "requires a json_schema"),
        (
            {
                "target": {
                    "json_schema": {
                        "type": "object",
                        "properties": {
                            "pay": {
                                "oneOf": [
                                    {"type": "object", "properties": {"iban": {}}},
                                    {"type": "object", "properties": {"card": {}}},
                                ]
                            }
                        },
                    }
                }
            },
            "Add a native_template",
        ),
        ({"target": {"json_schema": {"type": "broken"}}}, "invalid JSON Schema"),
        ({"target": {"json_schema": {"type": "array"}}}, "object"),
        (
            {
                "target": {
                    "json_schema": {
                        "type": "object",
                        "properties": {"total": {"$ref": "https://example.com/schema"}},
                    }
                }
            },
            "only local",
        ),
        (
            {
                "target": {
                    "json_schema": {
                        "type": "object",
                        "patternProperties": {".*": {"type": "string"}},
                    }
                }
            },
            "unsupported",
        ),
        (
            {
                "target": {"json_schema": SCHEMA},
                "extraction_output_mode": "schema_constrained",
            },
            "vLLM API engine",
        ),
        ({"target": NATIVE, "extraction_preset": "unknown"}, "not found"),
        (
            {
                "target": {"json_schema": SCHEMA},
                "extraction_preset": "granite_vision_4_1",
                "extraction_input_channels": "text",
            },
            "does not accept a text",
        ),
        (
            {
                "target": {"json_schema": SCHEMA},
                "extraction_preset": "granite_vision_4_1",
                "extraction_input_channels": "image_and_text",
            },
            "does not accept a text",
        ),
        (
            {"target": NATIVE, "extraction_custom_config": {}},
            "Custom extraction configuration",
        ),
    ],
)
async def test_incompatible_requests_fail_before_queue(
    extraction_app, options, message
):
    app, orchestrator = extraction_app
    options = dict(options)
    body: dict = {
        "options": options,
        "sources": [{"kind": "http", "url": "https://example.com/test.pdf"}],
    }
    if "target" in options:
        body["extraction_spec"] = options.pop("target")
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        response = await client.post(
            "/v1/extract/source/async",
            headers={"X-Api-Key": "stage10-key"},
            json=body,
        )
    assert response.status_code == 422, response.text
    assert message in response.text
    orchestrator.enqueue.assert_not_awaited()


async def test_every_engine_queues_an_extraction_task(extraction_app):
    app, orchestrator = extraction_app
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        response = await client.post(
            "/v1/extract/source/async",
            headers={"X-Api-Key": "stage10-key"},
            json={
                "extraction_spec": {"json_schema": SCHEMA},
                "sources": [{"kind": "http", "url": "https://example.com/test.pdf"}],
            },
        )
    assert response.status_code == 200, response.text
    assert response.json()["task_id"] == "extract"
    orchestrator.enqueue.assert_awaited_once()
    kwargs = orchestrator.enqueue.await_args.kwargs
    assert kwargs["task_type"] == TaskType.EXTRACT
    assert kwargs["extract_spec"].json_schema == SCHEMA


def _nested_schema(levels: int) -> dict:
    schema: dict = {"type": "string"}
    for _ in range(levels):
        schema = {"type": "object", "properties": {"a": schema}}
    return schema


@pytest.mark.parametrize("engine", list(AsyncEngine), ids=lambda e: e.value)
@pytest.mark.parametrize(
    "spec, message",
    [
        ({"json_schema": SCHEMA, **NATIVE}, "native_template is disabled"),
        ({"json_schema": SCHEMA, "instructions": "x" * 101}, "101 characters"),
        ({"json_schema": _nested_schema(6)}, "levels deep"),
    ],
)
async def test_input_policy_applies_on_every_engine(monkeypatch, engine, spec, message):
    monkeypatch.setattr(
        docling_serve_settings, "allow_extraction_native_template", False
    )
    monkeypatch.setattr(
        docling_serve_settings, "max_extraction_instructions_length", 100
    )
    monkeypatch.setattr(docling_serve_settings, "max_extraction_schema_depth", 4)
    monkeypatch.setattr(docling_serve_settings, "eng_kind", AsyncEngine.LOCAL)
    orchestrator = SimpleNamespace(enqueue=AsyncMock())
    app = create_app()
    app.dependency_overrides[get_async_orchestrator] = lambda: orchestrator
    monkeypatch.setattr(docling_serve_settings, "eng_kind", engine)
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        response = await client.post(
            "/v1/extract/source/async",
            json={
                "extraction_spec": spec,
                "sources": [{"kind": "http", "url": "https://example.com/test.pdf"}],
            },
        )
    assert response.status_code == 422, response.text
    assert message in response.text
    orchestrator.enqueue.assert_not_awaited()


async def test_too_many_callbacks_fail_before_queue(extraction_app, monkeypatch):
    app, orchestrator = extraction_app
    monkeypatch.setattr(docling_serve_settings, "enable_callbacks", True)
    limit = docling_serve_settings.max_callbacks_per_request
    body = {
        "extraction_spec": {"json_schema": SCHEMA},
        "sources": [{"kind": "http", "url": "https://example.com/test.pdf"}],
        "callbacks": [{"url": f"https://example.com/cb{i}"} for i in range(limit + 1)],
    }
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        response = await client.post(
            "/v1/extract/source/async",
            headers={"X-Api-Key": "stage10-key"},
            json=body,
        )
    assert response.status_code == 422, response.text
    assert "Too many callbacks" in response.text
    orchestrator.enqueue.assert_not_awaited()


@pytest.mark.parametrize(
    "preset, target, channels",
    [
        ("nuextract_2b", NATIVE, "text"),
        ("nuextract_2b", {"json_schema": SCHEMA, **NATIVE}, "text"),
        ("nuextract_3", {"json_schema": SCHEMA}, "image_and_text"),
        ("granite_vision_4_1", {"json_schema": SCHEMA}, "image"),
        ("lift", {"json_schema": SCHEMA}, "text"),
    ],
)
async def test_valid_targets_forward_unchanged_and_isolated(
    extraction_app, preset, target, channels
):
    app, orchestrator = extraction_app
    payload = {
        "extraction_spec": deepcopy(target),
        "options": {
            "extraction_preset": preset,
            "extraction_input_channels": channels,
            "page_range": [2, 5],
        },
        "sources": [{"kind": "http", "url": "https://example.com/test.pdf"}],
        "target": {"kind": "inbody"},
    }
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        for instructions in ("First request.", "Second request."):
            payload["extraction_spec"]["instructions"] = instructions
            response = await client.post(
                "/v1/extract/source/async",
                headers={
                    "X-Api-Key": "stage10-key",
                    docling_serve_settings.eng_ray_tenant_id_header: "tenant-a",
                },
                json=payload,
            )
            assert response.status_code == 200, response.text
            forwarded = orchestrator.enqueue.await_args.kwargs
            assert (
                forwarded["extract_spec"].model_dump(mode="json", exclude_none=True)
                == payload["extraction_spec"]
            )
            assert forwarded["extract_options"].page_range == (2, 5)
            assert forwarded["metadata"] == {"tenant_id": "tenant-a"}
            assert forwarded["targets"][0].kind == "inbody"
            assert str(forwarded["sources"][0].url) == "https://example.com/test.pdf"
            assert forwarded["callbacks"] == []
    first, second = [
        call.kwargs["extract_spec"] for call in orchestrator.enqueue.await_args_list
    ]
    assert first.instructions == "First request."
    assert second.instructions == "Second request."


def _extract_payload():
    return {
        "extraction_spec": {"json_schema": deepcopy(SCHEMA)},
        "sources": [{"kind": "http", "url": "https://example.com/test.pdf"}],
        "target": {"kind": "inbody"},
    }


@pytest.mark.parametrize(
    "header, status_code",
    [
        (None, 200),
        ("1.0.0", 200),
        # A client that is newer than the server gets the server version.
        ("1.9.0", 200),
        ("0.9.0", 422),
        ("2.0.0", 422),
        ("latest", 422),
    ],
)
@pytest.mark.asyncio
async def test_accepted_result_version_is_checked_and_stored_on_the_task(
    extraction_app, header, status_code
):
    app, orchestrator = extraction_app
    headers = {"X-Api-Key": "stage10-key"}
    if header is not None:
        headers[ACCEPT_EXTRACTION_VERSION_HEADER] = header
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        response = await client.post(
            "/v1/extract/source/async", headers=headers, json=_extract_payload()
        )

    assert response.status_code == status_code, response.text
    if status_code == 200:
        forwarded = orchestrator.enqueue.await_args.kwargs
        assert forwarded["target_extraction_version"] == header
    else:
        assert ACCEPT_EXTRACTION_VERSION_HEADER in response.json()["detail"]
        orchestrator.enqueue.assert_not_awaited()


@pytest.mark.asyncio
async def test_request_whose_result_cannot_be_downgraded_fails_before_queue(
    extraction_app, monkeypatch
):
    """A result that an older client cannot parse must not be produced for it."""
    monkeypatch.setattr(
        extraction_compat, "EXTRACTION_RESULT_VERSION_HISTORY", ("1.0.0", "1.1.0")
    )
    monkeypatch.setattr(extraction_compat, "EXTRACTION_RESULT_VERSION", "1.1.0")
    monkeypatch.setattr(
        extraction_compat, "required_extraction_result_version", lambda _: "1.1.0"
    )
    app, orchestrator = extraction_app
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        rejected = await client.post(
            "/v1/extract/source/async",
            headers={
                "X-Api-Key": "stage10-key",
                ACCEPT_EXTRACTION_VERSION_HEADER: "1.0.0",
            },
            json=_extract_payload(),
        )
        assert rejected.status_code == 422, rejected.text
        assert "needs extraction result version 1.1.0" in rejected.json()["detail"]
        orchestrator.enqueue.assert_not_awaited()

        accepted = await client.post(
            "/v1/extract/source/async",
            headers={
                "X-Api-Key": "stage10-key",
                ACCEPT_EXTRACTION_VERSION_HEADER: "1.1.0",
            },
            json=_extract_payload(),
        )
        assert accepted.status_code == 200, accepted.text


@pytest.mark.parametrize(
    "engine, mode, schema, message",
    [
        ("api", "schema_constrained", SCHEMA, None),
        ("api", "schema_constrained", None, "requires extraction_spec.json_schema"),
        (
            "api",
            "schema_constrained",
            {
                "type": "object",
                "properties": {"total": {"type": "number"}},
                "dependentRequired": {"total": ["other"]},
            },
            "unsupported vLLM",
        ),
        ("api_ollama", "schema_constrained", SCHEMA, "vLLM API engine"),
    ],
)
async def test_custom_decoder_mode_preflight(
    monkeypatch, engine, mode, schema, message
):
    from docling.datamodel.extraction_options import ExtractionVlmOptions

    monkeypatch.setattr(docling_serve_settings, "eng_kind", AsyncEngine.LOCAL)
    monkeypatch.setattr(docling_serve_settings, "enable_remote_services", True)
    monkeypatch.setattr(docling_serve_settings, "allow_custom_extraction_config", True)
    custom = ExtractionVlmOptions.from_preset("nuextract_2b").model_dump(mode="json")
    custom["engine_options"] = {
        "engine_type": engine,
        "url": "http://offline.test/v1/chat/completions",
    }
    orchestrator = SimpleNamespace(
        enqueue=AsyncMock(
            return_value=Task(task_id="extract", task_type=TaskType.EXTRACT)
        ),
        get_queue_position=AsyncMock(return_value=0),
    )
    app = create_app()
    app.dependency_overrides[get_async_orchestrator] = lambda: orchestrator
    target = {**NATIVE, **({"json_schema": schema} if schema is not None else {})}
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        response = await client.post(
            "/v1/extract/source/async",
            json={
                "extraction_spec": target,
                "options": {
                    "extraction_custom_config": custom,
                    "extraction_output_mode": mode,
                },
                "sources": [{"kind": "http", "url": "https://example.com/test.pdf"}],
            },
        )
    if message is not None:
        assert response.status_code == 422, response.text
        assert message in response.text
        orchestrator.enqueue.assert_not_awaited()
    else:
        assert response.status_code == 200, response.text
        assert (
            orchestrator.enqueue.await_args.kwargs[
                "extract_options"
            ].extraction_output_mode
            == mode
        )


async def test_extraction_requires_authentication_before_queue(extraction_app):
    app, orchestrator = extraction_app
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        response = await client.post(
            "/v1/extract/source/async",
            json={
                "extraction_spec": NATIVE,
                "options": {},
                "sources": [{"kind": "http", "url": "https://example.com/test.pdf"}],
            },
        )
    assert response.status_code == 401
    orchestrator.enqueue.assert_not_awaited()


@pytest.mark.parametrize(
    "result_kind",
    ["ExtractionResult", "PresignedArtifactResult", "RemoteTargetResult", "failure"],
)
async def test_extraction_result_unions_preserve_tenant_and_durable_shape(
    monkeypatch, result_kind
):
    monkeypatch.setattr(docling_serve_settings, "single_use_results", False)
    task = Task(
        task_id="extract",
        task_type=TaskType.EXTRACT,
        task_status="failure" if result_kind == "failure" else "success",
        metadata={"tenant_id": "tenant-a"},
    )
    if result_kind == "failure":
        outcome = StoredFailureOutcome(
            failure=PublicFailureInfo(
                category="internal",
                message="Extraction failed.",
                retryable=False,
                phase="execution",
            )
        )
    else:
        result = {"kind": result_kind}
        if result_kind == "ExtractionResult":
            result["documents"] = [
                {
                    "source_index": 0,
                    "source_uri": "s3://bucket/a.md",
                    "filename": "a.md",
                    "status": "success",
                    "items": [
                        {
                            "scope": {"kind": "document"},
                            "extracted_data": {"total": 5},
                            "raw_text": '{"total":5}',
                            "validation_status": "passed",
                            "inference_metadata": {"usage": {"total_tokens": 9}},
                        }
                    ],
                },
                {
                    "source_index": 0,
                    "source_uri": "s3://bucket/b.pdf",
                    "filename": "b.pdf",
                    "status": "partial_success",
                    "items": [
                        {
                            "scope": {"kind": "page", "page_no": 5},
                            "raw_text": "invalid",
                            "errors": [
                                {
                                    "component_type": "model",
                                    "module_name": "ExtractionVlmPipeline",
                                    "error_message": "schema mismatch",
                                    "category": "inference_failure",
                                }
                            ],
                            "validation_status": "failed",
                        },
                        {
                            "scope": {"kind": "page", "page_no": 6},
                            "validation_status": "not_run",
                        },
                    ],
                },
            ]
        elif result_kind == "PresignedArtifactResult":
            result["documents"] = [
                {
                    "source_index": 0,
                    "source_uri": "s3://bucket/a.md",
                    "filename": "a.md",
                    "status": "success",
                    "artifacts": [
                        {
                            "artifact_type": "extraction",
                            "mime_type": "application/json",
                            "uri": "https://storage.test/result.json",
                        }
                    ],
                }
            ]
        durable = DoclingTaskResult.model_validate(
            {
                "result": result,
                "processing_time": 1,
                "num_converted": 2,
                "num_succeeded": 1,
                "num_partially_succeeded": 1,
                "num_failed": 0,
            }
        )
        outcome = StoredSuccessOutcome.model_validate_json(
            StoredSuccessOutcome(result=durable).model_dump_json()
        )
    orchestrator = SimpleNamespace(
        task_status=AsyncMock(return_value=task),
        task_outcome=AsyncMock(return_value=outcome),
        get_queue_position=AsyncMock(return_value=0),
    )
    app = create_app()
    app.dependency_overrides[get_async_orchestrator] = lambda: orchestrator
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        for tenant in ("tenant-b", None):
            headers = (
                {docling_serve_settings.eng_ray_tenant_id_header: tenant}
                if tenant
                else {}
            )
            response = await client.get("/v1/result/extract", headers=headers)
            assert response.status_code == 404
            orchestrator.task_outcome.assert_not_awaited()
        headers = {docling_serve_settings.eng_ray_tenant_id_header: "tenant-a"}
        response = await client.get("/v1/result/extract", headers=headers)
        poll = await client.get("/v1/status/poll/extract", headers=headers)
        assert poll.status_code == 200
        assert poll.json()["task_type"] == "extract"
    assert response.status_code == 200, response.text
    body = response.json()
    if result_kind == "failure":
        assert body["kind"] == "TaskFailureResult"
        assert body["failure"]["message"] == "Extraction failed."
    else:
        assert body["num_partially_succeeded"] == 1
        if result_kind == "ExtractionResult":
            assert (
                body["documents"] == durable.result.model_dump(mode="json")["documents"]
            )
            assert body["documents"][0]["items"][0]["scope"] == {"kind": "document"}
            assert body["documents"][1]["items"][0]["scope"]["page_no"] == 5
            assert "pages" not in body["documents"][0]
            assert "input" not in body["documents"][0]
        elif result_kind == "PresignedArtifactResult":
            assert (
                body["documents"][0]["artifacts"][0]["uri"]
                == "https://storage.test/result.json"
            )
        else:
            assert "documents" not in body


@pytest.mark.parametrize(
    "engine, params, message",
    [
        ("api_lmstudio", {}, "chat_template_kwargs require"),
        ("api_ollama", {}, "chat_template_kwargs require"),
        ("api", {"messages": []}, "request-owned"),
        ("api", {"chat_template_kwargs": {"template": "static"}}, "request-owned"),
        (
            "api",
            {"chat_template_kwargs": {"mode": "unstructured"}},
            "requires structured mode",
        ),
    ],
)
async def test_api_transport_incompatibility_fails_before_queue(
    monkeypatch, engine, params, message
):
    from docling.datamodel.extraction_options import ExtractionVlmOptions

    monkeypatch.setattr(docling_serve_settings, "eng_kind", AsyncEngine.LOCAL)
    monkeypatch.setattr(docling_serve_settings, "enable_remote_services", True)
    monkeypatch.setattr(docling_serve_settings, "allow_custom_extraction_config", True)
    custom = ExtractionVlmOptions.from_preset("nuextract_2b").model_dump(mode="json")
    custom["engine_options"] = {"engine_type": engine, "params": params}
    orchestrator = SimpleNamespace(enqueue=AsyncMock())
    app = create_app()
    app.dependency_overrides[get_async_orchestrator] = lambda: orchestrator
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        response = await client.post(
            "/v1/extract/source/async",
            json={
                "extraction_spec": NATIVE,
                "options": {"extraction_custom_config": custom},
                "sources": [{"kind": "http", "url": "https://example.com/test.pdf"}],
            },
        )
    assert response.status_code == 422, response.text
    assert message in response.text
    orchestrator.enqueue.assert_not_awaited()
