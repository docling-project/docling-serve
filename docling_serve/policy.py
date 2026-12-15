from __future__ import annotations

import ipaddress
import json
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from types import MappingProxyType
from typing import Annotated, Any, Literal, NoReturn, TypeVar, Union, get_args
from urllib.parse import urlparse

from fastapi import HTTPException, status
from pydantic import BaseModel, Field, JsonValue, create_model

from docling.datamodel.base_models import FormatToExtensions, InputFormat
from docling.datamodel.extraction import ExtractionSpec
from docling.datamodel.extraction_options import ChannelSelection
from docling.datamodel.pipeline_options import VlmExtractionPipelineOptions
from docling.datamodel.service.options import (
    ConvertDocumentsOptions,
)
from docling.datamodel.service.requests import (
    AnyHttpSourceRequest,
    BaseChunkDocumentsRequest,
    BatchConvertSourcesRequest,
    BatchSourceRequestItem,
    ConvertSourcesRequest,
    ExtractSourcesRequest,
    ExtractTargetRequest,
    FileSourceRequest,
    KnownBatchSourceRequestItem,
    KnownBatchTargetRequest,
    SourceRequestItem,
    TargetRequest,
)
from docling.datamodel.service.targets import (
    InBodyTarget,
    PresignedUrlTarget,
)
from docling.datamodel.vlm_engine_options import ApiVlmEngineOptions
from docling.models.extraction.prompt_utils import (
    prepare_api_request_options,
    prepare_output_target,
    prepare_target,
)
from docling_core.types.doc import ImageRefMode
from docling_jobkit.connectors.connector_factory import (
    SourceConnectorFactory,
    TargetConnectorFactory,
    get_source_connector_factory,
    get_target_connector_factory,
)
from docling_jobkit.connectors.errors import (
    SourceConnectorConfigError,
    TargetConnectorConfigError,
)
from docling_jobkit.convert.extraction_manager import (
    DocumentExtractionManager,
    DocumentExtractionManagerConfig,
)

from docling_serve.settings import DoclingServeSettings


def _models_by_kind(annotation: Any) -> dict[str, type[BaseModel]]:
    """Concrete discriminator models from a possibly nested annotation."""
    if isinstance(annotation, type) and issubclass(annotation, BaseModel):
        kind = annotation.model_fields.get("kind")
        return (
            {kind.default: annotation} if kind and isinstance(kind.default, str) else {}
        )

    models: dict[str, type[BaseModel]] = {}
    for member in get_args(annotation):
        models.update(_models_by_kind(member))
    return models


def _source_kinds(annotation: Any) -> frozenset[str]:
    """Discriminator kinds from nested source unions."""
    return frozenset(_models_by_kind(annotation))


# Derived from the endpoint source unions so it can never drift past what the
# request models actually accept; allowed_source_types only ever narrows this.
ALL_SOURCE_TYPES = _source_kinds(SourceRequestItem) | _source_kinds(
    BatchSourceRequestItem
)
# Kinds that are only reachable via the convert/chunk endpoint schema
# (SourceRequestItem). They carry their payload inline in the request body and
# have no storage-connector equivalent, so allowed_source_types — which is
# intended to gate storage connectors on the batch endpoint — must not block
# them on the convert/chunk endpoints.
_INLINE_SOURCE_KINDS = _source_kinds(SourceRequestItem)
ALL_TARGET_TYPES = _source_kinds(TargetRequest)
_ConvertRequestT = TypeVar(
    "_ConvertRequestT", ConvertSourcesRequest, BatchConvertSourcesRequest
)

_REMOTE_EXCLUDED_SOURCE_KINDS = frozenset({"local_path"})
_REMOTE_EXCLUDED_TARGET_KINDS = frozenset({"local_path"})
_IMAGE_EXPORT_MODES = frozenset(mode.value for mode in ImageRefMode)


def _reject(detail: str) -> NoReturn:
    """Every policy rejection is a 422 carrying a human-readable reason."""
    raise HTTPException(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail=detail
    )


@dataclass(frozen=True, slots=True)
class Stage:
    """A pipeline stage that requests configure through a preset.

    Request options are named after ``name`` (``<name>_preset``,
    ``<name>_custom_config``); settings and converter-manager registries after
    ``key`` (``default_<key>_preset``, ``custom_<key>_presets``,
    ``allow_custom_<key>_config``, ``<key>_preset_registry``).
    """

    name: str
    label: str
    key: str | None = None
    custom_config: bool = True
    # Whether admins can add custom presets (``custom_<key>_presets``).
    custom_presets: bool = True
    # Deprecated request fields that also carry a client-chosen model. They are
    # gated by the same allow_custom_* setting as the custom config.
    legacy_custom_options: tuple[str, ...] = ()
    # docling options class whose get_preset() describes built-in presets.
    presets_class: str | None = None
    # Pipelines that run this stage; None when every pipeline may run it.
    pipelines: frozenset[str] | None = None

    @property
    def option(self) -> str:
        return f"{self.name}_preset"

    @property
    def custom_config_options(self) -> tuple[str, ...]:
        if not self.custom_config:
            return ()
        return (f"{self.name}_custom_config", *self.legacy_custom_options)

    def setting(self, template: str) -> str:
        return template.format(self.key or self.name)


_STANDARD = frozenset({"standard"})

# The single description of the configurable stages: it drives request
# validation and the stages advertised by /capabilities, so the two cannot
# drift apart. A new stage only needs an entry here.
STAGES: tuple[Stage, ...] = (
    Stage("ocr", "OCR", pipelines=_STANDARD),
    Stage(
        "layout",
        "layout",
        presets_class="LayoutObjectDetectionOptions",
        pipelines=_STANDARD,
    ),
    Stage("table_structure", "table structure", pipelines=_STANDARD),
    Stage(
        "vlm_pipeline",
        "VLM",
        key="vlm",
        legacy_custom_options=("vlm_pipeline_model_local", "vlm_pipeline_model_api"),
        presets_class="VlmConvertOptions",
        pipelines=frozenset({"vlm"}),
    ),
    Stage(
        "picture_description",
        "picture description",
        legacy_custom_options=("picture_description_local", "picture_description_api"),
        presets_class="PictureDescriptionVlmEngineOptions",
    ),
    Stage(
        "picture_classification",
        "picture classification",
        presets_class="DocumentPictureClassifierOptions",
    ),
    Stage("code_formula", "code/formula", presets_class="CodeFormulaVlmOptions"),
    Stage(
        "chart_extraction",
        "chart extraction",
        presets_class="ChartExtractionVlmEngineOptions",
    ),
    Stage("chunking", "chunking", custom_config=False),
    Stage(
        "asr",
        "ASR",
        custom_config=False,
        custom_presets=False,
        presets_class="InlineAsrOptions",
    ),
)


@dataclass(frozen=True, slots=True)
class PresetRef:
    """What may be said publicly about a preset: never the admin's config."""

    source: Literal["default", "docling", "custom"]
    # The docling built-in preset to describe, if any.
    docling_id: str | None = None


@dataclass(frozen=True, slots=True)
class StagePolicy:
    stage: Stage
    default_preset: str
    presets: Mapping[str, PresetRef]
    custom_config_allowed: bool


def validate_source_target_pairing(
    sources: list[Any],
    target: Any,
    policy: ServicePolicy,
) -> None:
    """Reject expandable sources paired with a non-storage target.

    Bucket/drive sources can fan out into many documents, so their results must
    go to a storage target that writes each document out directly. Non-expandable
    sources (file/http) may use any target, including storage targets.
    """
    expandable = sorted(
        {
            source.kind
            for source in sources
            if policy.source_factory.supports(source.kind)
            and policy.source_factory.is_expandable(source)
        }
    )
    result_mode = (
        policy.target_factory.result_mode(target)
        if policy.target_factory.supports(target)
        else None
    )
    # Expandable sources require a storage-style target that can handle one or
    # more outputs per discovered document. Both artifact storage targets and
    # database targets satisfy that requirement.
    if expandable and result_mode not in {"artifacts", "database"}:
        target_kind = target.kind if target is not None else None
        _reject(
            f"sources of kind {expandable} can expand into multiple documents "
            "and require a storage target with artifact result mode; "
            f"got target kind '{target_kind}'."
        )


@dataclass(frozen=True, slots=True)
class ExtractionInputPolicy:
    """Operator limits for the caller text that reaches the extraction model."""

    allow_native_template: bool = False
    allow_instructions: bool = True
    max_instructions_length: int = 2000
    max_schema_size: int = 65536
    max_schema_keys: int = 500
    max_schema_depth: int = 32
    strip_schema_annotations: bool = False


@dataclass(frozen=True, slots=True)
class ServicePolicy:
    max_document_timeout: float
    max_images_scale: float
    stages: Mapping[str, StagePolicy]
    allowed_source_types: frozenset[str]
    allowed_target_types: frozenset[str]
    allowed_pipelines: frozenset[str]
    default_pipeline: str
    callbacks_enabled: bool
    custom_extraction_enabled: bool
    artifact_storage_enabled: bool
    allow_server_identity_for_tasks: bool
    max_sources_per_request: int
    max_callbacks_per_request: int
    allowed_image_export_modes: frozenset[str]
    source_factory: SourceConnectorFactory
    target_factory: TargetConnectorFactory
    extraction_manager: DocumentExtractionManager
    extraction_input: ExtractionInputPolicy = ExtractionInputPolicy()


def _configured_types(
    configured: list[str] | None,
    *,
    defaults: frozenset[str],
    available: frozenset[str],
    setting: str,
) -> frozenset[str]:
    if configured is None:
        return defaults

    requested = frozenset(configured)
    unavailable = requested - available
    if unavailable:
        raise ValueError(f"{setting} contains unavailable kinds: {sorted(unavailable)}")
    return requested


def _storage_target_models(
    factory: TargetConnectorFactory,
) -> dict[str, type[BaseModel]]:
    """Registered non-local target kinds that store results (artifacts or database)."""
    return {
        kind: model
        for kind, model in factory.registered_config_types_by_kind.items()
        if kind not in _REMOTE_EXCLUDED_TARGET_KINDS
        and factory.result_mode_for_kind(kind) in {"artifacts", "database"}
    }


def _closed_union(models: dict[str, type[BaseModel]]) -> Any:
    members = tuple(models.values())
    if not members:
        return type(None)
    if len(members) == 1:
        return members[0]
    return Annotated[Union[members], Field(discriminator="kind")]  # type: ignore[valid-type]


def build_batch_request_model(
    policy: ServicePolicy,
) -> type[BatchConvertSourcesRequest]:
    """Build the closed batch request model advertised by this deployment."""
    known_batch_sources = _models_by_kind(KnownBatchSourceRequestItem)
    all_known_sources = _models_by_kind(SourceRequestItem) | known_batch_sources
    source_models = {
        kind: model
        for kind, model in known_batch_sources.items()
        if kind in policy.allowed_source_types
    }
    source_models.update(
        {
            kind: model
            for kind, model in policy.source_factory.registered_config_types_by_kind.items()
            if kind in policy.allowed_source_types
            and kind not in all_known_sources
            and kind not in _REMOTE_EXCLUDED_SOURCE_KINDS
        }
    )

    known_batch_targets = _models_by_kind(KnownBatchTargetRequest)
    target_models = {
        kind: model
        for kind, model in known_batch_targets.items()
        if kind in policy.allowed_target_types
    }
    target_models.update(
        {
            kind: model
            for kind, model in _storage_target_models(policy.target_factory).items()
            if kind in policy.allowed_target_types and kind not in ALL_TARGET_TYPES
        }
    )
    for kind, connector_model in (source_models | target_models).items():
        try:
            connector_model.model_json_schema()
        except Exception as exc:
            raise ValueError(
                f"Connector kind {kind!r} cannot produce JSON Schema."
            ) from exc

    source_union = _closed_union(source_models)
    target_union = _closed_union(target_models)
    model = create_model(
        "BatchConvertSourcesRequest",
        __base__=BatchConvertSourcesRequest,
        sources=(list[source_union], Field(min_length=1)),  # type: ignore[valid-type]
        target=(target_union | None, None),
        targets=(list[target_union] | None, None),  # type: ignore[valid-type,arg-type]
    )
    model.model_json_schema()
    return model


def build_extract_request_model(
    policy: ServicePolicy, default_target: Any
) -> type[ExtractSourcesRequest]:
    """Build the closed extraction request model advertised by this deployment."""
    known_sources = _models_by_kind(KnownBatchSourceRequestItem)
    source_models = {
        kind: model
        for kind, model in known_sources.items()
        if kind in policy.allowed_source_types
    }
    source_models.update(
        {
            kind: model
            for kind, model in policy.source_factory.registered_config_types_by_kind.items()
            if kind in policy.allowed_source_types and kind not in source_models
        }
    )

    target_models = {
        kind: model
        for kind, model in _models_by_kind(ExtractTargetRequest).items()
        if kind in policy.allowed_target_types
    }
    target_models.update(
        {
            kind: model
            for kind, model in _storage_target_models(policy.target_factory).items()
            # Extraction writes result files only; database targets do not apply.
            if policy.target_factory.result_mode_for_kind(kind) == "artifacts"
            and kind in policy.allowed_target_types
            and kind not in target_models
        }
    )
    source_union = _closed_union(source_models)
    target_union = _closed_union(target_models)
    model = create_model(
        "ExtractSourcesRequest",
        __base__=ExtractSourcesRequest,
        sources=(list[source_union], Field(min_length=1)),  # type: ignore[valid-type]
        target=(target_union, default_target),
    )
    model.model_json_schema()
    return model


def _preset_ref(
    preset_id: str, entry: Mapping[str, Any], custom_ids: set[str]
) -> PresetRef:
    if preset_id == "default":
        return PresetRef("default")
    if preset_id in custom_ids:
        return PresetRef("custom")
    if entry.get("source") == "docling":
        return PresetRef("docling", str(entry.get("preset_id", preset_id)))
    # Built into jobkit without a docling preset (e.g. table structure).
    return PresetRef("docling")


def _build_stage_policies(
    settings: DoclingServeSettings, manager: Any
) -> Mapping[str, StagePolicy]:
    """Read each stage's presets from the converter manager's registries.

    The registries are what the workers enforce, so validating against them
    rejects at the API exactly what a worker would reject later. Only preset
    ids and their origin are kept: custom preset options stay in the manager.
    """
    stages: dict[str, StagePolicy] = {}
    for stage in STAGES:
        registry: Mapping[str, Mapping[str, Any]] = getattr(
            manager, stage.setting("{}_preset_registry")
        )
        custom_ids = (
            set(getattr(settings, stage.setting("custom_{}_presets")))
            if stage.custom_presets
            else set()
        )
        stages[stage.name] = StagePolicy(
            stage=stage,
            default_preset=str(getattr(settings, stage.setting("default_{}_preset"))),
            presets=MappingProxyType(
                {
                    preset_id: _preset_ref(preset_id, entry, custom_ids)
                    for preset_id, entry in registry.items()
                }
            ),
            custom_config_allowed=stage.custom_config
            and bool(getattr(settings, stage.setting("allow_custom_{}_config"))),
        )
    return MappingProxyType(stages)


# jobkit registers a "default" OCR preset alias for its configured default and
# keeps it registered through any allowed_ocr_presets.
_DEFAULT_OCR_PRESET_ALIAS = "default"


def build_service_policy(
    settings: DoclingServeSettings, manager: Any = None
) -> ServicePolicy:
    """Derive the request policy from the settings.

    ``manager`` is the converter manager whose preset registries define the
    allowed presets; by default one is built from ``settings``. Building it
    only fills the registries, no model is loaded.
    """
    # Imported here to keep the converter stack off the module import path.
    from docling_jobkit.convert.manager import (
        SUPPORTED_PIPELINES,
        DoclingConverterManager,
    )

    source_factory = get_source_connector_factory(settings.allow_external_plugins)
    target_factory = get_target_connector_factory(settings.allow_external_plugins)
    available_source_types = (
        ALL_SOURCE_TYPES | frozenset(source_factory.registered_kinds)
    ) - _REMOTE_EXCLUDED_SOURCE_KINDS
    available_target_types = (
        ALL_TARGET_TYPES | frozenset(_storage_target_models(target_factory))
    ) - _REMOTE_EXCLUDED_TARGET_KINDS
    allowed_source_types = _configured_types(
        settings.allowed_source_types,
        defaults=ALL_SOURCE_TYPES,
        available=available_source_types,
        setting="allowed_source_types",
    )
    allowed_target_types = _configured_types(
        settings.allowed_target_types,
        defaults=ALL_TARGET_TYPES,
        available=available_target_types,
        setting="allowed_target_types",
    )
    # Only pipelines the converter manager can dispatch.
    supported_pipelines = frozenset(pipeline.value for pipeline in SUPPORTED_PIPELINES)
    allowed_pipelines = _configured_types(
        settings.allowed_pipelines,
        defaults=supported_pipelines,
        available=supported_pipelines,
        setting="allowed_pipelines",
    )
    # jobkit resolves an omitted `pipeline` to the default, so it must be one
    # the deployment accepts; otherwise every such request would fail.
    if settings.default_pipeline not in allowed_pipelines:
        raise ValueError(
            f"default_pipeline {settings.default_pipeline!r} is not in "
            f"allowed_pipelines {sorted(allowed_pipelines)}; set "
            "DOCLING_SERVE_DEFAULT_PIPELINE to one of them."
        )

    # Unknown modes are ignored rather than rejected, as before.
    allowed_image_export_modes = (
        _IMAGE_EXPORT_MODES
        if settings.allowed_image_export_modes is None
        else frozenset(settings.allowed_image_export_modes) & _IMAGE_EXPORT_MODES
    )

    # Built last, so the clearer startup errors above are reported first.
    if manager is None:
        from docling_serve.orchestrator_factory import _build_cm_config

        manager = DoclingConverterManager(_build_cm_config(settings))

    stages = _build_stage_policies(settings, manager)
    # A request that omits `ocr_preset` runs the configured default, so the
    # default must be a preset the deployment accepts. The "default" alias is
    # always registered, so it does not count.
    ocr = stages["ocr"]
    ocr_presets = sorted(set(ocr.presets) - {_DEFAULT_OCR_PRESET_ALIAS})
    if ocr.default_preset not in ocr_presets:
        raise ValueError(
            f"default_ocr_preset {ocr.default_preset!r} is not in "
            f"allowed_ocr_presets {ocr_presets}; set "
            "DOCLING_SERVE_DEFAULT_OCR_PRESET to one of them."
        )

    extraction_manager = DocumentExtractionManager(
        DocumentExtractionManagerConfig(
            artifacts_path=settings.artifacts_path,
            options_cache_size=settings.options_cache_size,
            enable_remote_services=settings.enable_remote_services,
            allow_external_plugins=settings.allow_external_plugins,
            max_num_pages=settings.max_num_pages,
            max_file_size=settings.max_file_size,
            allowed_formats=(
                [InputFormat(f) for f in settings.allowed_extraction_formats]
                if settings.allowed_extraction_formats is not None
                else None
            ),
            default_extraction_preset=settings.default_extraction_preset,
            allowed_extraction_presets=settings.allowed_extraction_presets,
            custom_extraction_presets=settings.custom_extraction_presets,
            allow_custom_extraction_config=settings.allow_custom_extraction_config,
            allowed_extraction_engines=settings.allowed_extraction_engines,
            strip_extraction_schema_annotations=(
                settings.strip_extraction_schema_annotations
            ),
        )
    )
    extraction_manager.resolve_extraction_model()

    return ServicePolicy(
        max_document_timeout=settings.max_document_timeout,
        max_images_scale=settings.max_images_scale,
        stages=stages,
        allowed_source_types=allowed_source_types,
        allowed_target_types=allowed_target_types,
        allowed_pipelines=allowed_pipelines,
        default_pipeline=settings.default_pipeline,
        callbacks_enabled=settings.enable_callbacks,
        custom_extraction_enabled=settings.allow_custom_extraction_config,
        artifact_storage_enabled=settings.artifact_storage_enabled,
        allow_server_identity_for_tasks=settings.allow_server_identity_for_tasks,
        max_sources_per_request=settings.max_sources_per_request,
        max_callbacks_per_request=settings.max_callbacks_per_request,
        allowed_image_export_modes=allowed_image_export_modes,
        source_factory=source_factory,
        target_factory=target_factory,
        extraction_manager=extraction_manager,
        extraction_input=ExtractionInputPolicy(
            allow_native_template=settings.allow_extraction_native_template,
            allow_instructions=settings.allow_extraction_instructions,
            max_instructions_length=settings.max_extraction_instructions_length,
            max_schema_size=settings.max_extraction_schema_size,
            max_schema_keys=settings.max_extraction_schema_keys,
            max_schema_depth=settings.max_extraction_schema_depth,
            strip_schema_annotations=settings.strip_extraction_schema_annotations,
        ),
    )


def resolve_default_target(policy: ServicePolicy) -> TargetRequest:
    """Pick a target for requests that omit one.

    Clients drop fields left at their model default, so an omitted ``target``
    arrives carrying whatever default the request model happens to declare —
    which may not be a target this deployment allows, falsely tripping the
    policy checks with a 422. Resolve the omitted case to something the
    deployment actually supports instead: prefer presigned whenever artifact
    storage is enabled (keeps result payloads out of the response body), and
    otherwise fall back to inbody. If inbody is not allowed either the request
    is misconfigured; return it anyway and let validation surface a clear error.
    """
    if (
        "presigned_url" in policy.allowed_target_types
        and policy.artifact_storage_enabled
    ):
        return PresignedUrlTarget()
    return InBodyTarget()


def normalize_convert_options(
    options: ConvertDocumentsOptions, policy: ServicePolicy
) -> ConvertDocumentsOptions:
    updates: dict[str, Any] = {}

    if options.document_timeout is None:
        updates["document_timeout"] = policy.max_document_timeout

    # Placeholder export mode discards all image data, so generating images would
    # be wasted work. Coerce the include_* flags off rather than rejecting the
    # request: include_images defaults to True, so a 422 here would fail requests
    # purely on a default the caller never set.
    if options.image_export_mode == ImageRefMode.PLACEHOLDER:
        if options.include_images:
            updates["include_images"] = False
        if options.include_page_images:
            updates["include_page_images"] = False

    # The request model hard-codes ocr_preset="auto", so an omitted preset would
    # reach the converter as "auto" and bypass default_ocr_preset (or fail, when
    # the allowlist excludes "auto"). Send jobkit's "default" alias instead.
    # Leave it alone when ocr_custom_config is set: there "auto" means "use the
    # custom config", and any other preset is rejected by the request model.
    if (
        not {"ocr_preset", "ocr_engine"} & options.model_fields_set
        and not options.ocr_custom_config
    ):
        updates["ocr_preset"] = _DEFAULT_OCR_PRESET_ALIAS

    if not updates:
        return options
    return options.model_copy(update=updates, deep=True)


def normalize_request(
    request: _ConvertRequestT, policy: ServicePolicy
) -> _ConvertRequestT:
    return request.model_copy(
        update={"options": normalize_convert_options(request.options, policy)},
        deep=True,
    )


def _check_stages(options: ConvertDocumentsOptions, policy: ServicePolicy) -> None:
    # The converter manager enforces the same rules, but only once a worker
    # picks the task up, so a rejected request would be accepted and then fail
    # as an opaque internal error. Reject it here instead.
    for stage_policy in policy.stages.values():
        stage = stage_policy.stage
        preset = getattr(options, stage.option, None)
        if preset is not None and preset not in stage_policy.presets:
            _reject(
                f"{stage.option} '{preset}' is not allowed. "
                f"Allowed values: {sorted(stage_policy.presets)}."
            )
        if stage_policy.custom_config_allowed:
            continue
        for option in stage.custom_config_options:
            if getattr(options, option, None):
                _reject(
                    f"Custom {stage.label} configuration ({option}) is disabled "
                    f"by server policy. Use {stage.option} or ask your "
                    "administrator to enable it."
                )


def validate_convert_options(
    options: ConvertDocumentsOptions, policy: ServicePolicy
) -> None:
    if options.document_timeout is not None:
        if options.document_timeout <= 0:
            _reject("document_timeout must be greater than 0.")
        if options.document_timeout > policy.max_document_timeout:
            _reject(
                "document_timeout exceeds the configured maximum "
                f"of {policy.max_document_timeout} seconds."
            )
    if options.images_scale > policy.max_images_scale:
        _reject(
            f"images_scale exceeds the configured maximum of {policy.max_images_scale}."
        )

    image_export_mode = getattr(
        options.image_export_mode, "value", options.image_export_mode
    )
    if image_export_mode not in policy.allowed_image_export_modes:
        _reject(
            f"image_export_mode '{image_export_mode}' is not allowed. "
            f"Allowed values: {sorted(policy.allowed_image_export_modes)}."
        )

    # An unset pipeline resolves to the default, which is always allowed.
    if (
        options.pipeline is not None
        and options.pipeline.value not in policy.allowed_pipelines
    ):
        _reject(
            f"pipeline '{options.pipeline.value}' is not allowed. "
            f"Allowed values: {sorted(policy.allowed_pipelines)}."
        )

    _check_stages(options, policy)


def validate_target_kind(target_kind: str, policy: ServicePolicy) -> None:
    if target_kind not in policy.allowed_target_types:
        _reject(
            f"target kind '{target_kind}' is not allowed. "
            f"Allowed values: {sorted(policy.allowed_target_types)}."
        )


def validate_source_kinds(
    sources: Any,
    policy: ServicePolicy,
    *,
    skip_kinds: frozenset[str] = frozenset(),
) -> None:
    for source in sources:
        if source.kind in skip_kinds:
            continue
        if source.kind not in policy.allowed_source_types:
            _reject(
                f"source kind '{source.kind}' is not allowed. "
                f"Allowed values: {sorted(policy.allowed_source_types)}."
            )


def validate_server_identity(
    sources: Sequence[Any], targets: Sequence[Any], policy: ServicePolicy
) -> None:
    """Reject sources and targets that carry no credentials of their own.

    Such a connector would act with the identity of the server, so a client could
    use storage that only the server can access. The workers enforce the same rule;
    this check reports it before the task is queued. Managed presigned storage is
    operator configuration and is not affected.
    """
    if policy.allow_server_identity_for_tasks:
        return
    for role, items, factory in (
        ("source", sources, policy.source_factory),
        ("target", targets, policy.target_factory),
    ):
        for item in items:
            if item.kind not in factory.registered_kinds:
                continue
            try:
                config = factory.validate_config(item)
            except (SourceConnectorConfigError, TargetConnectorConfigError):
                continue  # Reported with its own message when the task is built.
            if factory.uses_server_identity(config):
                _reject(
                    f"{role} kind '{item.kind}' requires explicit credentials in the "
                    "request; use of the server identity is not enabled."
                )


def _validate_callback_url(callback: Any) -> None:
    """Reject callback URLs the server must not reach out to.

    Only http/https schemes are allowed, and the host must not be a private,
    unspecified, loopback, link-local, multicast or reserved IP literal.
    Blocking these at the gate stops callback-based SSRF (e.g. cloud metadata
    at 169.254.0.0/16). `is_unspecified` (0.0.0.0, ::) is explicit because
    ``ipaddress.is_private`` only covers it on Python 3.14+.
    Hostnames pass through here: their address is only known at request time
    (and can rebind), so they cannot be reliably blocked at validation.
    shortcut: hostnames are not blocked; upgrade when per-request DNS
    resolution can be applied before the outbound callback is issued.
    """
    url = str(callback.url)
    parts = urlparse(url)
    if parts.scheme not in ("http", "https"):
        _reject(
            f"Callback URL scheme '{parts.scheme}' is not allowed; use http or https."
        )
    try:
        address = ipaddress.ip_address(parts.hostname or "")
    except ValueError:
        return
    if (
        address.is_private
        or address.is_unspecified
        or address.is_loopback
        or address.is_link_local
        or address.is_multicast
        or address.is_reserved
    ):
        _reject(f"Callback URL targets a restricted address: {url}")


def validate_callbacks(callbacks: Sequence[Any] | None, policy: ServicePolicy) -> None:
    """Reject callbacks when the server disables them or a request has too many.

    Callbacks make the server send requests to URLs chosen by the client, so
    operators can turn them off (``DOCLING_SERVE_ENABLE_CALLBACKS=false``).
    The count limit bounds how many outbound requests one task can cause.
    Each callback URL is also screened so the server cannot be turned into an
    SSRF oracle against private/link-local addresses.
    """
    if not callbacks:
        return
    if not policy.callbacks_enabled:
        _reject("Callbacks are disabled by server policy.")
    if len(callbacks) > policy.max_callbacks_per_request:
        _reject(
            f"Too many callbacks: {len(callbacks)} exceeds the "
            f"maximum of {policy.max_callbacks_per_request}."
        )
    for callback in callbacks:
        _validate_callback_url(callback)


def _validate_common(
    options: ConvertDocumentsOptions,
    sources: Sequence[Any],
    callbacks: Sequence[Any] | None,
    policy: ServicePolicy,
    *,
    skip_source_kinds: frozenset[str] = frozenset(),
) -> None:
    """Checks shared by the convert, batch and chunk requests."""
    validate_convert_options(options, policy)
    validate_source_kinds(sources, policy, skip_kinds=skip_source_kinds)
    validate_callbacks(callbacks, policy)
    if len(sources) > policy.max_sources_per_request:
        _reject(
            f"Too many sources: {len(sources)} exceeds the "
            f"maximum of {policy.max_sources_per_request}."
        )


def _validate_presigned_target(target: Any, policy: ServicePolicy) -> None:
    if isinstance(target, PresignedUrlTarget) and not policy.artifact_storage_enabled:
        _reject(
            "Presigned URL target requires artifact storage to be configured "
            "and enabled on the server."
        )


def validate_convert_request(
    request: ConvertSourcesRequest, policy: ServicePolicy
) -> None:
    # Inline kinds (file, http) are intrinsic to the convert/chunk endpoint
    # schemas and must always be accepted there; allowed_source_types governs
    # storage connectors on the batch endpoint.
    _validate_common(
        request.options,
        request.sources,
        request.callbacks,
        policy,
        skip_source_kinds=_INLINE_SOURCE_KINDS,
    )
    validate_target_kind(request.target.kind, policy)
    validate_server_identity(request.sources, [request.target], policy)
    _validate_presigned_target(request.target, policy)
    validate_source_target_pairing(request.sources, request.target, policy)


def validate_batch_convert_request(
    request: BatchConvertSourcesRequest, policy: ServicePolicy
) -> None:
    _validate_common(request.options, request.sources, request.callbacks, policy)

    # Resolve the effective target list: `targets` takes precedence over the
    # singular `target` convenience field; fall back to a single-item list.
    effective_targets: list[Any] = request.targets or (
        [request.target] if request.target is not None else []
    )
    for t in effective_targets:
        _validate_presigned_target(t, policy)
    validate_server_identity(request.sources, effective_targets, policy)

    # `[None]` when no target was given: both fields are optional here, and an
    # expandable source still needs a storage target it can fan out into.
    # validate_source_target_pairing reports the missing target and passes any
    # request whose sources cannot expand.
    for t in effective_targets or [None]:
        validate_source_target_pairing(request.sources, t, policy)


def _reject_extraction_input(detail: str) -> NoReturn:
    raise HTTPException(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail=detail
    )


def _json_shape(value: JsonValue) -> tuple[int, int]:
    """Return the nesting depth and the number of object keys of a JSON value.

    The walk is iterative, so a deep value cannot exhaust the Python stack.
    """
    max_depth = 0
    keys = 0
    stack: list[tuple[JsonValue, int]] = [(value, 1)]
    while stack:
        node, depth = stack.pop()
        if isinstance(node, dict):
            max_depth = max(max_depth, depth)
            keys += len(node)
            stack.extend((child, depth + 1) for child in node.values())
        elif isinstance(node, list):
            max_depth = max(max_depth, depth)
            stack.extend((child, depth + 1) for child in node)
    return max_depth, keys


def _check_definition_size(
    name: str, value: dict[str, JsonValue], limits: ExtractionInputPolicy
) -> None:
    size = len(json.dumps(value, separators=(",", ":")).encode("utf-8"))
    if size > limits.max_schema_size:
        _reject_extraction_input(
            f"extraction_spec.{name} is {size} bytes; the server maximum is "
            f"{limits.max_schema_size} bytes."
        )
    depth, keys = _json_shape(value)
    if depth > limits.max_schema_depth:
        _reject_extraction_input(
            f"extraction_spec.{name} is nested {depth} levels deep; the server "
            f"maximum is {limits.max_schema_depth}."
        )
    if keys > limits.max_schema_keys:
        _reject_extraction_input(
            f"extraction_spec.{name} has {keys} object keys; the server maximum "
            f"is {limits.max_schema_keys}."
        )


def validate_extraction_spec(
    spec: ExtractionSpec, limits: ExtractionInputPolicy
) -> None:
    """Apply the operator limits for caller text that reaches the model."""
    if spec.native_template is not None:
        if not limits.allow_native_template:
            _reject_extraction_input(
                "extraction_spec.native_template is disabled by server policy. "
                "Use extraction_spec.json_schema."
            )
        _check_definition_size("native_template", spec.native_template, limits)
    if spec.json_schema is not None:
        _check_definition_size("json_schema", spec.json_schema, limits)
    if spec.instructions is not None:
        if not limits.allow_instructions:
            _reject_extraction_input(
                "extraction_spec.instructions is disabled by server policy."
            )
        if len(spec.instructions) > limits.max_instructions_length:
            _reject_extraction_input(
                f"extraction_spec.instructions has {len(spec.instructions)} "
                "characters; the server maximum is "
                f"{limits.max_instructions_length}."
            )


def validate_extract_request(
    request: ExtractSourcesRequest, policy: ServicePolicy
) -> None:
    # Size limits run first, before any schema walk in the preflight below.
    validate_extraction_spec(request.extraction_spec, policy.extraction_input)
    validate_source_kinds(request.sources, policy)
    validate_target_kind(request.target.kind, policy)
    if request.options.extraction_custom_config is not None and (
        not policy.custom_extraction_enabled
    ):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Custom extraction configuration is disabled by server policy.",
        )
    allowed_formats = policy.extraction_manager.config.allowed_formats
    if allowed_formats is not None:
        for source in request.sources:
            if policy.source_factory.is_expandable(source):
                continue
            if isinstance(source, FileSourceRequest):
                name = source.filename
            elif isinstance(source, AnyHttpSourceRequest):
                name = urlparse(str(source.url)).path
            else:
                continue
            if not name:
                continue
            lower_name = name.lower()
            detected = next(
                (
                    fmt
                    for fmt, extensions in FormatToExtensions.items()
                    if any(lower_name.endswith(f".{ext.lower()}") for ext in extensions)
                ),
                None,
            )
            if detected is not None and detected not in allowed_formats:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                    detail=(
                        f"Input format '{detected.value}' is not allowed for extraction. "
                        f"Allowed values: {sorted(fmt.value for fmt in allowed_formats)}."
                    ),
                )
    validate_callbacks(request.callbacks, policy)
    if len(request.sources) > policy.max_sources_per_request:
        _reject(
            f"Too many sources: {len(request.sources)} exceeds the "
            f"maximum of {policy.max_sources_per_request}."
        )
    _validate_presigned_target(request.target, policy)
    if (
        policy.target_factory.supports(request.target)
        and policy.target_factory.result_mode(request.target) == "database"
    ):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Database/vector targets are not supported for extraction.",
        )
    try:
        resolved = policy.extraction_manager.resolve_extraction_model(request.options)
        VlmExtractionPipelineOptions(
            vlm_options=resolved,
            input_channels=request.options.extraction_input_channels
            or ChannelSelection.AUTO,
        )
        prepared = prepare_output_target(
            prepare_target(
                request.extraction_spec,
                resolved.model_spec,
                strip_annotations=policy.extraction_input.strip_schema_annotations,
            ),
            resolved.output_mode,
            resolved.engine_options.engine_type,
        )
        if isinstance(resolved.engine_options, ApiVlmEngineOptions):
            prepare_api_request_options(
                prepared, resolved.model_spec, resolved.engine_options
            )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail=str(exc)
        ) from exc
    validate_source_target_pairing(request.sources, request.target, policy)


def validate_chunk_request(
    request: BaseChunkDocumentsRequest, policy: ServicePolicy
) -> None:
    _validate_common(
        request.convert_options,
        request.sources,
        request.callbacks,
        policy,
        skip_source_kinds=_INLINE_SOURCE_KINDS,
    )
    validate_target_kind(request.target.kind, policy)
    validate_server_identity(request.sources, [request.target], policy)
    if isinstance(request.target, PresignedUrlTarget):
        _reject("presigned_url target is not supported for chunk endpoints.")
    validate_source_target_pairing(request.sources, request.target, policy)
