import importlib.metadata
import inspect
import json
import platform
import re
import sys
import types
from collections.abc import Callable
from typing import Annotated, Any, Union, get_args, get_origin

from fastapi import Depends, Form, Request
from fastapi.exceptions import RequestValidationError
from pydantic import AnyUrl, BaseModel, TypeAdapter, ValidationError
from starlette.datastructures import FormData


def _optional_version(name: str) -> str:
    """Report the version of a distribution that an install may leave out.

    ``docling-ibm-models`` and ``docling-parse`` are not declared by
    docling-serve: they arrive through optional extras of docling-slim, and
    ``models-local`` carries torch with it. The version banner is diagnostics,
    so an install without one of them has to keep starting.
    """
    try:
        return importlib.metadata.version(name)
    except importlib.metadata.PackageNotFoundError:
        return "not installed"


DOCLING_VERSIONS = {
    "docling-serve": importlib.metadata.version("docling-serve"),
    "docling-jobkit": importlib.metadata.version("docling-jobkit"),
    "docling": importlib.metadata.version("docling-slim"),
    "docling-core": importlib.metadata.version("docling-core"),
    "docling-ibm-models": _optional_version("docling-ibm-models"),
    "docling-parse": _optional_version("docling-parse"),
    "python": f"{sys.implementation.cache_tag} ({platform.python_version()})",
    "platform": platform.platform(),
}


def is_union(type_) -> bool:
    """Match both spellings of a union: ``Optional[X]``/``Union[X, Y]`` and ``X | Y``.

    They do not share an origin: `get_origin` returns `typing.Union` for the former
    and `types.UnionType` for the latter.
    """
    return get_origin(type_) in (Union, types.UnionType)


def is_pydantic_model(type_):
    try:
        if inspect.isclass(type_) and issubclass(type_, BaseModel):
            return True

        if is_union(type_):
            args = get_args(type_)
            return any(
                inspect.isclass(arg) and issubclass(arg, BaseModel)
                for arg in args
                if arg is not type(None)
            )

    except Exception:
        pass

    return False


def is_json_field(type_):
    """Return True for dict fields (including Optional[dict]) that
    must be accepted as JSON strings from multipart form data."""
    try:
        if get_origin(type_) is dict:
            return True
        if is_union(type_):
            for arg in get_args(type_):
                if arg is type(None):
                    continue
                if get_origin(arg) is dict:
                    return True
    except Exception:
        pass
    return False


def _jsonable(value: Any) -> Any:
    """Reduce a pydantic error payload to something the 422 response can carry.

    Pydantic puts the offending value in ``input`` and validator internals in
    ``ctx``; either can be a model instance or an exception object, which would
    either blow up or bloat the error response.
    """
    if isinstance(value, str | int | float | bool | type(None)):
        return value
    if isinstance(value, list | tuple):
        return [_jsonable(item) for item in value]
    if isinstance(value, dict):
        return {str(k): _jsonable(v) for k, v in value.items()}
    return str(value)


def _as_validation_errors(
    exc: ValidationError, loc_for: Callable[[tuple[Any, ...]], tuple[Any, ...]]
) -> list[dict[str, Any]]:
    """Re-anchor pydantic errors onto the multipart form field that carried them."""
    errors: list[dict[str, Any]] = []
    for error in exc.errors(include_url=False):
        loc = ("body", *loc_for(tuple(error.get("loc", ()))))
        new_error: dict[str, Any] = {
            "type": error.get("type", "value_error"),
            "loc": loc,
            "msg": error.get("msg", str(exc)),
        }
        # Model-level errors carry the whole options object as their input, which on
        # the form path is every field including the defaults the caller never sent.
        if "input" in error and loc != ("body",):
            new_error["input"] = _jsonable(error["input"])
        if error.get("ctx"):
            new_error["ctx"] = _jsonable(error["ctx"])
        errors.append(new_error)
    return errors


def _is_sequence_annotation(annotation: Any) -> bool:
    """Return True for sequence annotations extracted via ``FormData.getlist``."""
    origin = get_origin(annotation)
    if origin is Annotated:
        args = get_args(annotation)
        return bool(args) and _is_sequence_annotation(args[0])
    if origin in (list, tuple, set, frozenset):
        return True
    if is_union(annotation):
        return any(
            _is_sequence_annotation(arg)
            for arg in get_args(annotation)
            if arg is not type(None)
        )
    return False


def _was_submitted(
    submitted_form: FormData, form_field: str, *, is_sequence: bool
) -> bool:
    """Return True when the client actually sent *form_field* with a value.

    FastAPI treats a missing form field — and, for scalar fields, an empty
    string — as omitted and fills in the parameter default. Mirror that check
    against the submitted form so explicitly sent default values stay in
    ``model_fields_set`` while omitted or empty optional fields do not.
    """
    if form_field not in submitted_form:
        return False
    if is_sequence:
        return any(isinstance(item, str) for item in submitted_form.getlist(form_field))
    raw = submitted_form.get(form_field)
    return isinstance(raw, str) and raw != ""


def _build_form_parameter(
    field_name: str,
    model_field: Any,
    prefix: str,
) -> inspect.Parameter:
    """Build a single :class:`inspect.Parameter` for *field_name*."""
    annotation = model_field.annotation
    required = model_field.is_required()
    default = model_field.default
    examples = model_field.examples

    # Flatten nested Pydantic models and dict/list fields by accepting them as JSON strings
    if is_pydantic_model(annotation) or is_json_field(annotation):
        annotation = str

        def to_json(value: Any) -> str | None:
            if isinstance(value, BaseModel):
                value = value.model_dump(mode="json")
            return None if value is None else json.dumps(value)

        if not required:
            default = to_json(default)
        examples = examples and [to_json(ex) for ex in examples]

    form = Form(
        ... if required else default,
        description=model_field.description,
        examples=examples,
    )

    return inspect.Parameter(
        name=f"{prefix}{field_name}",
        kind=inspect.Parameter.POSITIONAL_ONLY,
        default=form,
        annotation=annotation,
    )


# Adapted from
# https://github.com/fastapi/fastapi/discussions/8971#discussioncomment-7892972
def FormDepends(
    cls: type[BaseModel], prefix: str = "", excluded_fields: list[str] = []
):
    new_parameters = []
    sequence_fields: set[str] = set()

    for field_name, model_field in cls.model_fields.items():
        if field_name in excluded_fields:
            continue
        param = _build_form_parameter(field_name, model_field, prefix)
        new_parameters.append(param)
        if _is_sequence_annotation(param.annotation):
            sequence_fields.add(field_name)

    request_param = "_request"
    used_names = {param.name for param in new_parameters}
    while request_param in used_names:
        request_param = f"_{request_param}"
    new_parameters.append(
        inspect.Parameter(
            name=request_param,
            kind=inspect.Parameter.KEYWORD_ONLY,
            annotation=Request,
        )
    )

    async def as_form_func(**data):
        request: Request = data.pop(request_param)
        submitted_form = await request.form()
        newdata = {}
        errors: list[dict[str, Any]] = []
        for field_name, model_field in cls.model_fields.items():
            if field_name in excluded_fields:
                continue
            form_field = f"{prefix}{field_name}"
            if not model_field.is_required() and not _was_submitted(
                submitted_form,
                form_field,
                is_sequence=field_name in sequence_fields,
            ):
                # The client did not send this field (or sent an empty scalar
                # field, which FastAPI treats as omitted): leave it out so the
                # model applies its own default and model_fields_set stays
                # truthful. Validators and normalizers that key on which fields
                # were set (e.g. deprecated option forwarding and server-default
                # presets) depend on this.
                continue
            value = data.get(form_field)
            newdata[field_name] = value
            annotation = model_field.annotation

            # Parse nested models and dict/list fields from JSON string
            if value is not None and is_pydantic_model(annotation):
                try:
                    validator = TypeAdapter(annotation)
                    newdata[field_name] = validator.validate_json(value)
                except ValidationError as e:
                    errors.extend(
                        _as_validation_errors(
                            e, lambda loc, name=form_field: (name, *loc)
                        )
                    )
            elif value is not None and is_json_field(annotation):
                try:
                    newdata[field_name] = json.loads(value)
                except ValueError as e:
                    errors.append(
                        {
                            "type": "json_invalid",
                            "loc": ("body", form_field),
                            "msg": f"Invalid JSON: {e}",
                            "input": value,
                        }
                    )

        if errors:
            raise RequestValidationError(errors)

        try:
            return cls(**newdata)
        except ValidationError as e:
            # Field, cross-field and model validators all land here; their locations
            # are model field names, which must be mapped back to form field names.
            raise RequestValidationError(
                _as_validation_errors(
                    e,
                    lambda loc: (f"{prefix}{loc[0]}", *loc[1:]) if loc else (),
                )
            ) from e

    sig = inspect.signature(as_form_func)
    sig = sig.replace(parameters=new_parameters)
    as_form_func.__signature__ = sig  # type: ignore

    return Depends(as_form_func)


# Validation errors meaning "this value is not a JSON object" — an unparsable
# string or a JSON scalar or array — which is the bare-URL form. Any other error
# came from a well-formed object and names the field that is wrong.
_NOT_A_JSON_OBJECT = frozenset({"json_invalid", "model_type"})


def parse_callback_item(value: str):
    """Decode one ``callbacks`` multipart form field value into a ``CallbackSpec``.

    Two accepted formats:

    * **Full JSON object** - ``{"url": "https://...", "headers": {...}, "ca_cert": "..."}``
    * **Bare URL** - ``https://hook.example.com/done``  (shortcut; headers and ca_cert
      default to their ``CallbackSpec`` defaults)

    A value that parses as a JSON object is the full form, and its own field
    errors are reported. Anything else is the bare-URL shortcut, so callers
    never need to JSON-encode a plain URL.
    """
    # Import here to avoid a hard dependency at module level when callbacks are unused.
    from docling.datamodel.service.callbacks import CallbackSpec

    value = value.strip()
    try:
        # Only a value that is not a JSON object may fall through to the URL
        # interpretation. Retrying an object there would discard the errors
        # naming the offending field and blame the whole value for not being a
        # URL. Pydantic already reports which of the two cases this is, so it
        # stays the single parser rather than pre-decoding the string here.
        try:
            return CallbackSpec.model_validate_json(value)
        except ValidationError as e:
            if any(err["type"] not in _NOT_A_JSON_OBJECT for err in e.errors()):
                raise
        # Treat the raw string as the callback URL.
        return CallbackSpec(url=AnyUrl(value))
    except ValidationError as e:
        raise RequestValidationError(
            _as_validation_errors(e, lambda loc: ("callbacks", *loc))
        ) from e


def _to_list_of_strings(input_value: Union[str, list[str]]) -> list[str]:
    def split_and_strip(value: str) -> list[str]:
        if re.search(r"[;,]", value):
            return [item.strip() for item in re.split(r"[;,]", value)]
        else:
            return [value.strip()]

    if isinstance(input_value, str):
        return split_and_strip(input_value)
    elif isinstance(input_value, list):
        result = []
        for item in input_value:
            result.extend(split_and_strip(str(item)))
        return result
    else:
        raise ValueError("Invalid input: must be a string or a list of strings.")


# Helper functions to parse inputs coming as Form objects
def _str_to_bool(value: Union[str, bool]) -> bool:
    if isinstance(value, bool):
        return value  # Already a boolean, return as-is
    if isinstance(value, str):
        value = value.strip().lower()  # Normalize input
        return value in ("true", "1", "yes")
    return False  # Default to False if none of the above matches
