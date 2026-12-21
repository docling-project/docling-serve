"""Stage presets and custom configs: validation and what /capabilities shows.

Both are driven by the same STAGES table and converter-manager registries, so
what /capabilities advertises is exactly what the API accepts.
"""

import pytest
from fastapi import HTTPException

from docling.datamodel.service.options import (
    ConvertDocumentsOptions,
    PictureDescriptionApi,
    PictureDescriptionLocal,
    VlmModelApi,
    VlmModelLocal,
)

from docling_serve.capabilities import build_capabilities
from docling_serve.policy import STAGES, build_service_policy, validate_convert_options
from docling_serve.settings import DoclingServeSettings

SECRET_REPO = "admin-only/secret-model"
SECRET_URL = "https://internal.example.invalid/v1/secret"

LEGACY_FIELDS = {
    "picture_description_local": (
        PictureDescriptionLocal(repo_id=SECRET_REPO),
        "allow_custom_picture_description_config",
    ),
    "picture_description_api": (
        PictureDescriptionApi(url=SECRET_URL),
        "allow_custom_picture_description_config",
    ),
    "vlm_pipeline_model_local": (
        VlmModelLocal(
            repo_id=SECRET_REPO,
            response_format="doctags",
            inference_framework="transformers",
        ),
        "allow_custom_vlm_config",
    ),
    "vlm_pipeline_model_api": (
        VlmModelApi(url=SECRET_URL, response_format="doctags"),
        "allow_custom_vlm_config",
    ),
}


@pytest.mark.parametrize("stage", STAGES, ids=lambda stage: stage.name)
def test_unknown_preset_is_rejected_for_every_stage(stage):
    policy = build_service_policy(DoclingServeSettings())
    options = ConvertDocumentsOptions(**{stage.option: "no-such-preset"})

    with pytest.raises(HTTPException) as excinfo:
        validate_convert_options(options, policy)

    assert excinfo.value.status_code == 422
    assert f"{stage.option} 'no-such-preset' is not allowed" in excinfo.value.detail


def test_preset_outside_allowed_list_is_rejected():
    policy = build_service_policy(
        DoclingServeSettings(allowed_vlm_presets=["granite_docling"])
    )

    validate_convert_options(
        ConvertDocumentsOptions(vlm_pipeline_preset="granite_docling"), policy
    )
    with pytest.raises(HTTPException, match="vlm_pipeline_preset 'smoldocling'"):
        validate_convert_options(
            ConvertDocumentsOptions(vlm_pipeline_preset="smoldocling"), policy
        )


def test_custom_preset_is_accepted():
    policy = build_service_policy(
        DoclingServeSettings(
            custom_picture_description_presets={
                "mine": {"engine_options": {"engine_type": "transformers"}}
            }
        )
    )

    validate_convert_options(
        ConvertDocumentsOptions(picture_description_preset="mine"), policy
    )


@pytest.mark.parametrize("field", LEGACY_FIELDS)
def test_deprecated_model_fields_follow_the_custom_config_setting(field):
    value, setting = LEGACY_FIELDS[field]
    options = ConvertDocumentsOptions(**{field: value})

    with pytest.raises(HTTPException) as excinfo:
        validate_convert_options(options, build_service_policy(DoclingServeSettings()))
    assert excinfo.value.status_code == 422
    assert field in excinfo.value.detail

    validate_convert_options(
        options, build_service_policy(DoclingServeSettings(**{setting: True}))
    )


def test_custom_config_disallowed_for_vlm_and_chart_extraction():
    policy = build_service_policy(DoclingServeSettings())
    for option in ("vlm_pipeline_custom_config", "chart_extraction_custom_config"):
        with pytest.raises(HTTPException, match=option):
            validate_convert_options(
                ConvertDocumentsOptions(**{option: {"engine_options": {}}}), policy
            )


def test_capabilities_presets_match_what_validation_accepts():
    settings = DoclingServeSettings(
        allowed_vlm_presets=["granite_docling"],
        allowed_ocr_presets=["rapidocr"],
        default_ocr_preset="rapidocr",
    )
    policy = build_service_policy(settings)
    stages = build_capabilities(settings, policy).stages

    for name, stage in stages.items():
        assert {p.id for p in stage.presets} == set(policy.stages[name].presets)
    assert {p.id for p in stages["vlm_pipeline"].presets} == {
        "default",
        "granite_docling",
    }
    assert {p.id for p in stages["ocr"].presets} == {"default", "rapidocr"}


def test_capabilities_never_show_custom_preset_configuration():
    settings = DoclingServeSettings(
        custom_vlm_presets={
            "internal": {
                "model_spec": {"repo_id": SECRET_REPO},
                "engine_options": {"engine_type": "api", "url": SECRET_URL},
            }
        },
        custom_picture_description_presets={
            "describe": {"engine_options": {"engine_type": "api", "url": SECRET_URL}}
        },
        custom_ocr_presets={"korean": {"kind": "rapidocr", "lang": ["korean"]}},
        default_vlm_preset="internal",
    )
    capabilities = build_capabilities(settings, build_service_policy(settings))
    payload = capabilities.model_dump_json()

    assert SECRET_REPO not in payload
    assert SECRET_URL not in payload
    assert 'korean"]' not in payload
    internal = next(
        p for p in capabilities.stages["vlm_pipeline"].presets if p.id == "internal"
    )
    assert internal.source == "custom"
    assert internal.name == "internal"
    assert internal.description is None


def test_capabilities_advertise_custom_config_only_when_allowed():
    settings = DoclingServeSettings(allow_custom_vlm_config=True)
    stages = build_capabilities(settings, build_service_policy(settings)).stages

    assert stages["vlm_pipeline"].custom_config_option == "vlm_pipeline_custom_config"
    assert all(
        stage.custom_config_option is None
        for name, stage in stages.items()
        if name != "vlm_pipeline"
    )


def test_capabilities_hide_stages_of_disallowed_pipelines():
    standard_only = DoclingServeSettings(allowed_pipelines=["standard"])
    stages = build_capabilities(
        standard_only, build_service_policy(standard_only)
    ).stages
    assert "vlm_pipeline" not in stages
    assert "ocr" in stages

    vlm_only = DoclingServeSettings(allowed_pipelines=["vlm"], default_pipeline="vlm")
    stages = build_capabilities(vlm_only, build_service_policy(vlm_only)).stages
    assert "vlm_pipeline" in stages
    assert {"ocr", "layout", "table_structure"}.isdisjoint(stages)
    assert "picture_description" in stages


def test_asr_presets_are_validated_and_advertised():
    settings = DoclingServeSettings(
        default_asr_preset="whisper_turbo", allowed_asr_presets=["whisper_turbo"]
    )
    policy = build_service_policy(settings)

    validate_convert_options(
        ConvertDocumentsOptions(asr_preset="whisper_turbo"), policy
    )
    with pytest.raises(HTTPException, match="asr_preset 'whisper_small'"):
        validate_convert_options(
            ConvertDocumentsOptions(asr_preset="whisper_small"), policy
        )

    asr = build_capabilities(settings, policy).stages["asr"]
    assert asr.default == "whisper_turbo"
    assert {p.id for p in asr.presets} == {"default", "whisper_turbo"}
    turbo = next(p for p in asr.presets if p.id == "whisper_turbo")
    assert turbo.name != "whisper_turbo"  # described by docling, not just the id
