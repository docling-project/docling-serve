"""The public capabilities document and the web UI routes.

`/v1/capabilities` tells clients which presets, targets and limits a deployment
accepts. It is public, so it must never leak admin configuration: custom
presets are exposed by id only.
"""

from unittest.mock import MagicMock, patch

import pytest
from fastapi.testclient import TestClient

from docling.datamodel.extraction_options import ExtractionVlmOptions

from docling_serve import app as app_module, capabilities as capabilities_module
from docling_serve.capabilities import build_capabilities
from docling_serve.policy import build_service_policy
from docling_serve.settings import (
    AsyncEngine,
    DoclingServeSettings,
    docling_serve_settings,
)

SECRET_VLM_PRESET = {
    "model_spec": {
        "name": "Secret model",
        "default_repo_id": "my-org/secret-model",
        "prompt": "Convert this page.",
        "response_format": "doctags",
    },
    "engine_options": {
        "engine_type": "api_openai",
        "url": "https://internal.example.com/v1/chat/completions",
        "headers": {"Authorization": "Bearer sk-secret-token"},
    },
}

SECRET_EXTRACTION_PRESET = {
    **ExtractionVlmOptions.from_preset("nuextract_2b").model_dump(mode="json"),
    "model_spec": {
        **ExtractionVlmOptions.from_preset("nuextract_2b").model_spec.model_dump(
            mode="json"
        ),
        **SECRET_VLM_PRESET["model_spec"],
    },
    "engine_options": SECRET_VLM_PRESET["engine_options"],
}


@pytest.fixture
def make_client(monkeypatch):
    """Build the app with settings overrides, without loading any model."""
    monkeypatch.setattr(app_module, "get_async_orchestrator", lambda: MagicMock())

    def _make(**overrides) -> TestClient:
        for name, value in overrides.items():
            monkeypatch.setattr(docling_serve_settings, name, value)
        # The converter manager is cached per process; rebuild it for the
        # overridden settings.
        capabilities_module._converter_manager.cache_clear()
        with patch.object(app_module, "setup_otel_instrumentation"):
            return TestClient(app_module.create_app())

    yield _make
    capabilities_module._converter_manager.cache_clear()


def _presets(body: dict, stage: str) -> dict[str, dict]:
    return {preset["id"]: preset for preset in body["stages"][stage]["presets"]}


def test_capabilities_are_public_and_describe_stages(make_client) -> None:
    client = make_client(api_key="top-secret")

    response = client.get("/v1/capabilities")

    assert response.status_code == 200
    body = response.json()
    assert body["features"]["api_key_required"] is True
    assert {"ocr", "layout", "table_structure", "vlm_pipeline"} <= set(body["stages"])
    vlm = body["stages"]["vlm_pipeline"]
    assert vlm["option"] == "vlm_pipeline_preset"
    assert vlm["default"] == docling_serve_settings.default_vlm_preset
    # Built-in docling presets carry their human-readable name.
    granite = _presets(body, "vlm_pipeline")["granite_docling"]
    assert granite["source"] == "docling"
    assert granite["name"] != "granite_docling"
    assert "dclx" in body["output_formats"]


def test_capabilities_can_be_disabled(make_client) -> None:
    client = make_client(enable_capabilities_endpoint=False)

    assert client.get("/v1/capabilities").status_code == 404


def test_allowed_presets_restrict_the_list(make_client) -> None:
    client = make_client(allowed_vlm_presets=["granite_docling"])

    body = client.get("/v1/capabilities").json()

    assert list(_presets(body, "vlm_pipeline")) == ["default", "granite_docling"]


def test_custom_presets_expose_only_their_id(make_client) -> None:
    client = make_client(custom_vlm_presets={"in-house": SECRET_VLM_PRESET})

    response = client.get("/v1/capabilities")

    preset = _presets(response.json(), "vlm_pipeline")["in-house"]
    assert preset == {
        "id": "in-house",
        "name": "in-house",
        "description": None,
        "source": "custom",
    }
    for secret in ("secret-model", "internal.example.com", "sk-secret-token"):
        assert secret not in response.text


def test_custom_config_option_follows_the_allow_setting(make_client) -> None:
    body = make_client(allow_custom_ocr_config=True).get("/v1/capabilities").json()
    assert body["stages"]["ocr"]["custom_config_option"] == "ocr_custom_config"

    body = make_client(allow_custom_ocr_config=False).get("/v1/capabilities").json()
    assert body["stages"]["ocr"]["custom_config_option"] is None


def test_ocr_presets_match_the_serve_policy(make_client) -> None:
    client = make_client(allowed_ocr_presets=["easyocr"])

    body = client.get("/v1/capabilities").json()

    # docling-serve validates ocr_preset itself, so only allowed engines are
    # listed (no "default" alias, which the policy would reject).
    assert list(_presets(body, "ocr")) == ["easyocr"]


def test_builtin_table_presets_are_not_custom(make_client) -> None:
    body = make_client().get("/v1/capabilities").json()

    table = _presets(body, "table_structure")
    assert table["tableformer_v1_accurate"]["source"] == "docling"


def test_versions_follow_show_version_info(make_client) -> None:
    body = make_client(show_version_info=True).get("/v1/capabilities").json()
    assert "docling-serve" in body["versions"]
    # Platform details stay behind /version.
    assert all(name.startswith("docling") for name in body["versions"])

    body = make_client(show_version_info=False).get("/v1/capabilities").json()
    assert body["versions"] is None


def test_ui_is_served_from_the_bundle(make_client, monkeypatch, tmp_path) -> None:
    (tmp_path / "index.html").write_text("<html>docling-ui</html>")
    monkeypatch.setattr(app_module, "UI_STATIC_PATH", tmp_path)
    client = make_client(enable_ui=True)

    index = client.get("/ui/")
    assert "docling-ui" in index.text
    assert index.headers["cache-control"] == "no-cache"
    # Browser navigations to client-side routes fall back to the SPA entry point.
    page = client.get("/ui/some/page", headers={"Accept": "text/html"})
    assert "docling-ui" in page.text
    # API routes keep priority over the frontend.
    assert client.get("/health").status_code == 200
    root = client.get("/", follow_redirects=False)
    assert root.status_code == 307
    assert root.headers["location"] == "ui/"


def test_ui_without_bundle_is_not_mounted(make_client, monkeypatch, tmp_path) -> None:
    monkeypatch.setattr(app_module, "UI_STATIC_PATH", tmp_path)
    client = make_client(enable_ui=True)

    assert client.get("/ui/").status_code == 404


def test_ui_is_disabled_by_default(make_client) -> None:
    client = make_client(enable_ui=False)

    assert client.get("/ui/").status_code == 404


def test_extraction_is_advertised_only_on_ray() -> None:
    settings = DoclingServeSettings(
        allowed_extraction_presets=["nuextract_2b", "in-house"],
        custom_extraction_presets={"in-house": SECRET_EXTRACTION_PRESET},
    )
    policy = build_service_policy(settings)
    assert build_capabilities(settings, policy).extraction is None

    settings.eng_kind = AsyncEngine.RAY
    capabilities = build_capabilities(settings, policy)

    extraction = capabilities.extraction
    assert extraction is not None
    assert extraction.option == "extraction_preset"
    assert extraction.custom_config_option is None
    assert extraction.default == settings.default_extraction_preset
    presets = {preset.id: preset for preset in extraction.presets}
    assert list(presets) == ["default", "nuextract_2b", "in-house"]
    assert presets["nuextract_2b"].source == "docling"
    assert presets["in-house"].model_dump() == {
        "id": "in-house",
        "name": "in-house",
        "description": None,
        "source": "custom",
    }
    body = capabilities.model_dump_json()
    for secret in ("secret-model", "internal.example.com", "sk-secret-token"):
        assert secret not in body


def test_extraction_capabilities_report_the_input_policy() -> None:
    settings = DoclingServeSettings(
        allow_extraction_native_template=True,
        allow_extraction_instructions=False,
        max_extraction_instructions_length=123,
        max_extraction_schema_size=4096,
        max_extraction_schema_keys=40,
        max_extraction_schema_depth=5,
        allowed_extraction_formats=["pdf", "image"],
    )
    policy = build_service_policy(settings)
    settings.eng_kind = AsyncEngine.RAY

    extraction = build_capabilities(settings, policy).extraction

    assert extraction is not None
    assert extraction.input.model_dump() == {
        "allow_native_template": True,
        "allow_instructions": False,
        "max_instructions_length": 123,
        "max_schema_size": 4096,
        "max_schema_keys": 40,
        "max_schema_depth": 5,
        "formats": ["pdf", "image"],
    }


def test_extraction_capabilities_default_input_policy_is_strict() -> None:
    settings = DoclingServeSettings()
    policy = build_service_policy(settings)
    settings.eng_kind = AsyncEngine.RAY

    extraction = build_capabilities(settings, policy).extraction

    assert extraction is not None
    assert extraction.input.allow_native_template is False
    assert extraction.input.allow_instructions is True
    assert extraction.input.max_instructions_length == 2000
    assert "pdf" in extraction.input.formats
    assert "zip" not in extraction.input.formats
