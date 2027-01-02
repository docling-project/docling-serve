"""Tests that FormDepends only reports the fields a client actually sent.

Regression coverage for #674 and #854: on the multipart endpoints every option
used to be passed to the model constructor, so `model_fields_set` claimed the
client had set every field. Comparing against the parameter default fixed
omitted fields (#680) but dropped values the client explicitly sent with the
field's default value, causing multipart endpoints to disagree with JSON
endpoints when an omitted option resolves to a server default (#794).
"""

from typing import Annotated, Any, Optional, Self
from unittest.mock import patch

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from httpx import ASGITransport, AsyncClient
from pydantic import BaseModel, Field, model_validator

from docling_jobkit.datamodel.task import Task

from docling_serve.helper_functions import FormDepends


class _NestedOptions(BaseModel):
    value: int = 1


class _Options(BaseModel):
    """Mirrors the deprecated-option shape of ConvertDocumentsOptions."""

    old_name: Annotated[str, Field(description="DEPRECATED: use new_name")] = "auto"
    new_name: Annotated[str, Field(description="Replacement option")] = "auto"
    do_ocr: bool = True
    ocr_lang: Optional[list[str]] = None
    formats: list[str] = ["md"]
    nested: Optional[_NestedOptions] = None
    nested_with_default: _NestedOptions = _NestedOptions()
    custom_config: Optional[dict[str, Any]] = None

    @model_validator(mode="after")
    def sync_deprecated_option(self) -> Self:
        if (
            "old_name" in self.model_fields_set
            and "new_name" not in self.model_fields_set
        ):
            object.__setattr__(self, "new_name", self.old_name)
        return self


def _client() -> TestClient:
    app = FastAPI()

    @app.post("/options")
    async def read_options(  # type: ignore[no-untyped-def]
        options: Annotated[_Options, FormDepends(_Options)],
    ):
        return {
            **options.model_dump(),
            "fields_set": sorted(options.model_fields_set),
        }

    return TestClient(app)


def test_deprecated_option_is_forwarded_to_its_replacement():
    response = _client().post("/options", data={"old_name": "tesseract"})
    assert response.status_code == 200
    body = response.json()
    assert body["fields_set"] == ["old_name"]
    assert body["new_name"] == "tesseract"


def test_explicit_replacement_wins_over_the_deprecated_option():
    response = _client().post(
        "/options", data={"old_name": "tesseract", "new_name": "easyocr"}
    )
    assert response.status_code == 200
    body = response.json()
    assert body["new_name"] == "easyocr"


def test_omitted_fields_keep_their_model_defaults():
    response = _client().post("/options", data={"do_ocr": "false"})
    assert response.status_code == 200
    body = response.json()
    assert body["fields_set"] == ["do_ocr"]
    assert body["do_ocr"] is False
    assert body["old_name"] == "auto"
    assert body["new_name"] == "auto"
    assert body["ocr_lang"] is None
    assert body["nested"] is None
    assert body["custom_config"] is None


def test_json_encoded_fields_are_still_parsed():
    response = _client().post(
        "/options",
        data={"nested": '{"value": 7}', "custom_config": '{"key": "value"}'},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["nested"] == {"value": 7}
    assert body["custom_config"] == {"key": "value"}
    assert body["fields_set"] == ["custom_config", "nested"]


def test_explicit_default_values_are_recorded_in_fields_set():
    response = _client().post(
        "/options",
        data={
            "new_name": "auto",
            "do_ocr": "true",
            "formats": "md",
            "nested_with_default": '{"value": 1}',
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["fields_set"] == [
        "do_ocr",
        "formats",
        "nested_with_default",
        "new_name",
    ]
    assert body["new_name"] == "auto"
    assert body["do_ocr"] is True
    assert body["formats"] == ["md"]
    assert body["nested_with_default"] == {"value": 1}


def test_explicit_default_replacement_wins_over_deprecated_option():
    response = _client().post(
        "/options", data={"old_name": "tesseract", "new_name": "auto"}
    )
    assert response.status_code == 200
    body = response.json()
    assert body["fields_set"] == ["new_name", "old_name"]
    assert body["new_name"] == "auto"


def test_empty_scalar_form_fields_are_treated_as_omitted():
    response = _client().post(
        "/options",
        data={
            "new_name": "",
            "do_ocr": "",
            "nested": "",
            "nested_with_default": "",
            "custom_config": "",
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["fields_set"] == []
    assert body["new_name"] == "auto"
    assert body["do_ocr"] is True
    assert body["nested"] is None
    assert body["nested_with_default"] == {"value": 1}
    assert body["custom_config"] is None


class _FakeOrchestrator:
    def __init__(self) -> None:
        self.enqueued: list[dict[str, Any]] = []

    async def enqueue(self, **kwargs: Any) -> Task:
        self.enqueued.append(kwargs)
        return Task.model_construct(
            task_id="task-form-defaults",
            task_type=kwargs["task_type"],
            sources=kwargs["sources"],
        )

    async def get_queue_position(self, task_id: str) -> int:
        del task_id
        return 0


def _make_convert_client(
    monkeypatch: pytest.MonkeyPatch,
    *,
    default_ocr_preset: str,
    allowed_ocr_presets: list[str] | None = None,
) -> tuple[AsyncClient, _FakeOrchestrator]:
    from docling_serve import app as app_module

    orchestrator = _FakeOrchestrator()
    monkeypatch.setattr(
        app_module.docling_serve_settings,
        "default_ocr_preset",
        default_ocr_preset,
    )
    monkeypatch.setattr(
        app_module.docling_serve_settings,
        "allowed_ocr_presets",
        allowed_ocr_presets,
    )
    monkeypatch.setattr(app_module, "get_async_orchestrator", lambda: orchestrator)
    with patch.object(app_module, "setup_otel_instrumentation"):
        app = app_module.create_app()
    client = AsyncClient(transport=ASGITransport(app=app), base_url="http://app.io")
    return client, orchestrator


def _file_payload(data: dict[str, str] | None = None) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "files": [("files", ("doc.md", b"# Title\n", "text/markdown"))],
    }
    if data is not None:
        payload["data"] = data
    return payload


@pytest.mark.asyncio
async def test_multipart_explicit_default_ocr_preset_matches_json(
    monkeypatch: pytest.MonkeyPatch,
):
    """Sending ocr_preset=auto explicitly keeps 'auto' instead of using server default."""
    client, orchestrator = _make_convert_client(
        monkeypatch, default_ocr_preset="tesseract"
    )
    async with client:
        json_resp = await client.post(
            "/v1/convert/source/async",
            json={
                "sources": [{"kind": "http", "url": "https://example.com/doc.pdf"}],
                "options": {"ocr_preset": "auto"},
            },
        )
        form_explicit = await client.post(
            "/v1/convert/file/async",
            **_file_payload({"ocr_preset": "auto"}),
        )
        form_omitted = await client.post(
            "/v1/convert/file/async",
            **_file_payload(),
        )
        form_empty = await client.post(
            "/v1/convert/file/async",
            **_file_payload({"ocr_preset": ""}),
        )
        chunk_explicit = await client.post(
            "/v1/chunk/hybrid/file/async",
            **_file_payload({"convert_ocr_preset": "auto"}),
        )
        chunk_omitted = await client.post(
            "/v1/chunk/hybrid/file/async",
            **_file_payload(),
        )

    assert json_resp.status_code == 200
    assert form_explicit.status_code == 200
    assert form_omitted.status_code == 200
    assert form_empty.status_code == 200
    assert chunk_explicit.status_code == 200
    assert chunk_omitted.status_code == 200
    assert [entry["convert_options"].ocr_preset for entry in orchestrator.enqueued] == [
        "auto",
        "auto",
        "default",
        "default",
        "auto",
        "default",
    ]


@pytest.mark.asyncio
async def test_multipart_rejects_disallowed_explicit_default_ocr_preset(
    monkeypatch: pytest.MonkeyPatch,
):
    """Sending a disallowed default ocr_preset returns 422 on both JSON and form."""
    client, orchestrator = _make_convert_client(
        monkeypatch,
        default_ocr_preset="easyocr",
        allowed_ocr_presets=["easyocr"],
    )
    async with client:
        json_resp = await client.post(
            "/v1/convert/source/async",
            json={
                "sources": [{"kind": "http", "url": "https://example.com/doc.pdf"}],
                "options": {"ocr_preset": "auto"},
            },
        )
        form_explicit = await client.post(
            "/v1/convert/file/async",
            **_file_payload({"ocr_preset": "auto"}),
        )
        form_omitted = await client.post(
            "/v1/convert/file/async",
            **_file_payload(),
        )
        form_empty = await client.post(
            "/v1/convert/file/async",
            **_file_payload({"ocr_preset": ""}),
        )

    assert json_resp.status_code == 422
    assert "ocr_preset 'auto' is not allowed" in json_resp.json()["detail"]
    assert form_explicit.status_code == 422
    assert "ocr_preset 'auto' is not allowed" in form_explicit.json()["detail"]
    assert form_omitted.status_code == 200
    assert form_empty.status_code == 200
    assert [entry["convert_options"].ocr_preset for entry in orchestrator.enqueued] == [
        "default",
        "default",
    ]
