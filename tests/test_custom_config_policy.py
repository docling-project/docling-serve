"""A custom stage config the server does not allow is rejected before enqueueing.

The converter manager checks the `allow_custom_*_config` flags too, but only
once a worker picks the task up. Without the API-side check, a disallowed
`ocr_custom_config` was accepted (200 on the async endpoints), then failed as
"Internal processing error." with a 404 from `/v1/result`, and the synchronous
endpoints answered 500 with the same opaque message (#622).
"""

import json
from unittest.mock import patch

import pytest
from fastapi import HTTPException
from httpx import ASGITransport, AsyncClient

from docling.datamodel.service.options import ConvertDocumentsOptions
from docling_jobkit.datamodel.task import Task

from docling_serve.policy import build_service_policy, validate_convert_options
from docling_serve.settings import DoclingServeSettings, docling_serve_settings

OCR_CUSTOM_CONFIG = {"kind": "easyocr", "lang": ["rs_cyrillic", "en"]}
CHART_CUSTOM_CONFIG = {"model_spec": {"name": "chart-model"}}

# option name -> setting that enables it
CUSTOM_CONFIG_SETTINGS = {
    "ocr_custom_config": "allow_custom_ocr_config",
    "layout_custom_config": "allow_custom_layout_config",
    "table_structure_custom_config": "allow_custom_table_structure_config",
    "picture_description_custom_config": "allow_custom_picture_description_config",
    "picture_classification_custom_config": (
        "allow_custom_picture_classification_config"
    ),
    "code_formula_custom_config": "allow_custom_code_formula_config",
}


class _FakeOrchestrator:
    def __init__(self) -> None:
        self.enqueued: list[dict] = []

    async def enqueue(self, **kwargs):
        self.enqueued.append(kwargs)
        return Task.model_construct(
            task_id="task-custom-config",
            task_type=kwargs["task_type"],
            sources=kwargs["sources"],
        )

    async def get_queue_position(self, task_id: str):
        del task_id
        return 0


def _make_client(monkeypatch, *, allow_custom_ocr_config: bool):
    from docling_serve import app as app_module

    orchestrator = _FakeOrchestrator()
    monkeypatch.setattr(
        app_module.docling_serve_settings,
        "allow_custom_ocr_config",
        allow_custom_ocr_config,
    )
    monkeypatch.setattr(app_module, "get_async_orchestrator", lambda: orchestrator)
    with patch.object(app_module, "setup_otel_instrumentation"):
        app = app_module.create_app()
    client = AsyncClient(transport=ASGITransport(app=app), base_url="http://app.io")
    return client, orchestrator


def _source_payload() -> dict:
    return {
        "sources": [{"kind": "http", "url": "https://example.com/doc.pdf"}],
        "options": {"ocr_custom_config": OCR_CUSTOM_CONFIG},
    }


def _file_form() -> dict:
    return {
        "files": [("files", ("doc.md", b"# Title\n\nSome text.\n", "text/markdown"))],
        "data": {"ocr_custom_config": json.dumps(OCR_CUSTOM_CONFIG)},
    }


@pytest.mark.parametrize("option", sorted(CUSTOM_CONFIG_SETTINGS))
def test_custom_config_rejected_unless_allowed(option: str):
    options = ConvertDocumentsOptions(**{option: {"kind": "anything"}})

    policy = build_service_policy(DoclingServeSettings())
    with pytest.raises(HTTPException) as excinfo:
        validate_convert_options(options, policy)
    assert excinfo.value.status_code == 422
    assert option in excinfo.value.detail
    assert "disabled by server policy" in excinfo.value.detail

    allowed = build_service_policy(
        DoclingServeSettings(**{CUSTOM_CONFIG_SETTINGS[option]: True})
    )
    validate_convert_options(options, allowed)


def test_ocr_preset_still_accepted_when_custom_config_disabled():
    policy = build_service_policy(DoclingServeSettings())
    validate_convert_options(ConvertDocumentsOptions(ocr_preset="easyocr"), policy)


@pytest.mark.asyncio
@pytest.mark.parametrize("path", ["/v1/convert/source", "/v1/convert/source/async"])
async def test_source_rejects_disallowed_ocr_custom_config(monkeypatch, path: str):
    client, orchestrator = _make_client(monkeypatch, allow_custom_ocr_config=False)
    async with client:
        response = await client.post(path, json=_source_payload())

    assert response.status_code == 422
    assert "Custom OCR configuration" in response.json()["detail"]
    assert orchestrator.enqueued == []


@pytest.mark.asyncio
@pytest.mark.parametrize("path", ["/v1/convert/file", "/v1/convert/file/async"])
async def test_file_rejects_disallowed_ocr_custom_config(monkeypatch, path: str):
    client, orchestrator = _make_client(monkeypatch, allow_custom_ocr_config=False)
    async with client:
        response = await client.post(path, **_file_form())

    assert response.status_code == 422
    assert "Custom OCR configuration" in response.json()["detail"]
    assert orchestrator.enqueued == []


@pytest.mark.asyncio
async def test_ocr_custom_config_enqueued_when_allowed(monkeypatch):
    client, orchestrator = _make_client(monkeypatch, allow_custom_ocr_config=True)
    async with client:
        source = await client.post("/v1/convert/source/async", json=_source_payload())
        file = await client.post("/v1/convert/file/async", **_file_form())

    assert source.status_code == 200
    assert file.status_code == 200
    assert len(orchestrator.enqueued) == 2


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "path, field",
    [
        ("/v1/convert/file/async", "chart_extraction_custom_config"),
        ("/v1/chunk/hybrid/file/async", "convert_chart_extraction_custom_config"),
    ],
)
async def test_chart_extraction_custom_config_form_field_is_enqueued_as_an_object(
    monkeypatch, path: str, field: str
):
    monkeypatch.setattr(
        docling_serve_settings, "allow_custom_chart_extraction_config", True
    )
    client, orchestrator = _make_client(monkeypatch, allow_custom_ocr_config=False)
    form = _file_form()
    form["data"] = {field: json.dumps(CHART_CUSTOM_CONFIG)}
    async with client:
        response = await client.post(path, **form)

    assert response.status_code == 200
    (enqueued,) = orchestrator.enqueued
    assert enqueued["convert_options"].chart_extraction_custom_config == (
        CHART_CUSTOM_CONFIG
    )
