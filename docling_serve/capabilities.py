"""Public description of what a docling-serve deployment allows.

The capabilities document is consumed by the web UI (and any other client) to
render only the options, presets and targets the deployment accepts. It must
never leak admin configuration: custom presets are exposed by id only, and no
model repository, engine option, endpoint or credential is included.
"""

import sys
from collections.abc import Callable
from typing import Literal

from pydantic import BaseModel, Field

from docling.datamodel.base_models import OutputFormat
from docling.datamodel.extraction_options import ExtractionVlmOptions

from docling_serve.policy import (
    EXPORTABLE_OUTPUT_FORMATS,
    PresetRef,
    ServicePolicy,
    StagePolicy,
    resolve_default_target,
)
from docling_serve.settings import AsyncEngine, DoclingServeSettings


class PresetInfo(BaseModel):
    id: str
    name: str
    description: str | None = None
    source: Literal["default", "docling", "custom"]


class StageCapabilities(BaseModel):
    option: str = Field(description="Request option selecting the preset.")
    custom_config_option: str | None = Field(
        default=None,
        description="Request option accepting a custom config, if the admin allows it.",
    )
    default: str = Field(description="Preset id that 'default' resolves to.")
    presets: list[PresetInfo]


class ExtractionInputCapabilities(BaseModel):
    """Operator limits on the extraction spec, checked before a task is queued."""

    allow_native_template: bool = Field(
        description="Whether requests may send extraction_spec.native_template."
    )
    allow_instructions: bool = Field(
        description="Whether requests may send extraction_spec.instructions."
    )
    max_instructions_length: int = Field(
        description="Maximum number of characters in extraction_spec.instructions."
    )
    max_schema_size: int = Field(
        description="Maximum size in bytes of json_schema and native_template, as compact JSON."
    )
    max_schema_keys: int = Field(
        description="Maximum number of object keys in json_schema and native_template."
    )
    max_schema_depth: int = Field(
        description="Maximum nesting depth of json_schema and native_template."
    )
    formats: list[str] = Field(description="Input formats that extraction accepts.")


class ExtractionCapabilities(StageCapabilities):
    input: ExtractionInputCapabilities


class TargetCapabilities(BaseModel):
    allowed: list[str]
    default: str


class PipelineCapabilities(BaseModel):
    allowed: list[str]
    default: str = Field(description="Pipeline used when a request omits it.")


class LimitsCapabilities(BaseModel):
    max_document_timeout: float
    max_images_scale: float
    max_sources_per_request: int
    max_callbacks_per_request: int
    max_num_pages: int | None = None
    max_file_size: int | None = None


class FeatureCapabilities(BaseModel):
    api_key_required: bool
    artifact_storage: bool
    callbacks: bool
    websocket: bool = True


class CapabilitiesResponse(BaseModel):
    versions: dict[str, str] | None = None
    stages: dict[str, StageCapabilities]
    extraction: ExtractionCapabilities | None = Field(
        default=None,
        description="Extraction presets; set only when the deployment runs extraction.",
    )
    sources: list[str]
    targets: TargetCapabilities
    output_formats: list[str]
    image_export_modes: list[str]
    pipelines: PipelineCapabilities
    limits: LimitsCapabilities
    features: FeatureCapabilities


def _preset_describer(class_name: str | None) -> Callable[[str], dict[str, str]]:
    """Return a lookup of human-readable name/description for docling presets."""
    if class_name is None:
        return lambda _preset_id: {}

    import docling.datamodel.pipeline_options as pipeline_options

    options_cls = getattr(pipeline_options, class_name, None)
    if options_cls is None:
        return lambda _preset_id: {}

    def describe(preset_id: str) -> dict[str, str]:
        try:
            preset = options_cls.get_preset(preset_id)
        except Exception:
            return {}
        info = {}
        if name := getattr(preset, "name", None):
            info["name"] = str(name)
        if description := getattr(preset, "description", None):
            info["description"] = str(description)
        return info

    return describe


def _preset_info(
    preset_id: str,
    ref: PresetRef,
    default_preset: str,
    describe: Callable[[str], dict[str, str]],
) -> PresetInfo:
    if ref.source == "default":
        return PresetInfo(
            id=preset_id, name=f"Server default ({default_preset})", source="default"
        )
    # Only docling built-in presets are described; for custom presets the
    # policy keeps nothing beyond their id.
    info = describe(ref.docling_id) if ref.docling_id else {}
    return PresetInfo(
        id=preset_id,
        name=info.get("name", preset_id),
        description=info.get("description"),
        source=ref.source,
    )


def _stage_capabilities(stage_policy: StagePolicy) -> StageCapabilities:
    stage = stage_policy.stage
    describe = _preset_describer(stage.presets_class)
    return StageCapabilities(
        option=stage.option,
        # Only the current field: deprecated ones are not advertised.
        custom_config_option=(
            stage.custom_config_options[0]
            if stage_policy.custom_config_allowed
            else None
        ),
        default=stage_policy.default_preset,
        presets=[
            _preset_info(preset_id, ref, stage_policy.default_preset, describe)
            for preset_id, ref in stage_policy.presets.items()
        ],
    )


def _build_stages(policy: ServicePolicy) -> dict[str, StageCapabilities]:
    # A stage that only runs in disallowed pipelines is not advertised.
    return {
        name: _stage_capabilities(stage_policy)
        for name, stage_policy in policy.stages.items()
        if stage_policy.stage.pipelines is None
        or stage_policy.stage.pipelines & policy.allowed_pipelines
    }


def _describe_extraction_preset(preset_id: str) -> dict[str, str]:
    try:
        preset = ExtractionVlmOptions.get_preset(preset_id)
    except Exception:
        return {}
    info = {"name": preset.name}
    if preset.description:
        info["description"] = preset.description
    return info


def _extraction_capabilities(
    settings: DoclingServeSettings, policy: ServicePolicy
) -> ExtractionCapabilities | None:
    # Only the Ray engine runs extraction; the endpoint answers 501 elsewhere.
    if settings.eng_kind != AsyncEngine.RAY:
        return None
    config = policy.extraction_manager.config
    custom_ids = set(config.custom_extraction_presets)
    preset_ids = config.allowed_extraction_presets
    if preset_ids is None:
        preset_ids = sorted(custom_ids | set(ExtractionVlmOptions.list_preset_ids()))
    refs = {"default": PresetRef("default")} | {
        preset_id: PresetRef("custom")
        if preset_id in custom_ids
        else PresetRef("docling", preset_id)
        for preset_id in preset_ids
    }
    limits = policy.extraction_input
    # Docling's own default list applies when the operator sets none.
    from docling.document_extractor import DEFAULT_EXTRACTION_FORMATS

    formats = config.allowed_formats or DEFAULT_EXTRACTION_FORMATS
    return ExtractionCapabilities(
        option="extraction_preset",
        custom_config_option=(
            "extraction_custom_config"
            if config.allow_custom_extraction_config
            else None
        ),
        default=config.default_extraction_preset,
        presets=[
            _preset_info(
                preset_id,
                ref,
                config.default_extraction_preset,
                _describe_extraction_preset,
            )
            for preset_id, ref in refs.items()
        ],
        input=ExtractionInputCapabilities(
            allow_native_template=limits.allow_native_template,
            allow_instructions=limits.allow_instructions,
            max_instructions_length=limits.max_instructions_length,
            max_schema_size=limits.max_schema_size,
            max_schema_keys=limits.max_schema_keys,
            max_schema_depth=limits.max_schema_depth,
            formats=[fmt.value for fmt in formats],
        ),
    )


def _bounded(value: int) -> int | None:
    return None if value >= sys.maxsize else value


def build_capabilities(
    settings: DoclingServeSettings,
    policy: ServicePolicy,
    versions: dict[str, str] | None = None,
) -> CapabilitiesResponse:
    """Describe the deployment from its policy, so it matches what is enforced."""
    return CapabilitiesResponse(
        # Only package versions: platform details stay behind /version.
        versions=(
            {k: v for k, v in versions.items() if k.startswith("docling")}
            if versions and settings.show_version_info
            else None
        ),
        stages=_build_stages(policy),
        extraction=_extraction_capabilities(settings, policy),
        sources=sorted(policy.allowed_source_types),
        targets=TargetCapabilities(
            allowed=sorted(policy.allowed_target_types),
            default=resolve_default_target(policy).kind,
        ),
        output_formats=[
            fmt.value for fmt in OutputFormat if fmt in EXPORTABLE_OUTPUT_FORMATS
        ],
        image_export_modes=sorted(policy.allowed_image_export_modes),
        pipelines=PipelineCapabilities(
            allowed=sorted(policy.allowed_pipelines),
            default=policy.default_pipeline,
        ),
        limits=LimitsCapabilities(
            max_document_timeout=policy.max_document_timeout,
            max_images_scale=policy.max_images_scale,
            max_sources_per_request=policy.max_sources_per_request,
            max_callbacks_per_request=policy.max_callbacks_per_request,
            max_num_pages=_bounded(settings.max_num_pages),
            max_file_size=_bounded(settings.max_file_size),
        ),
        features=FeatureCapabilities(
            api_key_required=bool(settings.api_key),
            artifact_storage=policy.artifact_storage_enabled,
            callbacks=policy.callbacks_enabled,
        ),
    )
