"""JSON Schema contract loading and row-level validation."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Iterable

from jsonschema import Draft202012Validator, FormatChecker
from jsonschema.exceptions import SchemaError
from referencing import Registry, Resource

from .io import read_json


class ContractError(ValueError):
    """Raised when a record violates a data contract."""


def schema_path(name: str, contracts_dir: Path | None = None) -> Path:
    if Path(name).name != name or not name.endswith(".schema.json"):
        raise ValueError(f"Expected a schema filename, got {name!r}")
    base = contracts_dir or Path("specs/002-verified-aia-dataset/contracts")
    candidate = base / name
    if not candidate.is_file():
        raise FileNotFoundError(f"Schema not found: {candidate}")
    return candidate


def validate_records(
    records: Iterable[Any],
    schema_name: str,
    *,
    source: str = "<records>",
    contracts_dir: Path | None = None,
) -> list[str]:
    path = schema_path(schema_name, contracts_dir)
    schema_dir = path.parent
    schemas: dict[str, dict[str, Any]] = {}
    for candidate in schema_dir.glob("*.schema.json"):
        loaded = read_json(candidate)
        loaded["$id"] = f"https://schemas.local/{candidate.name}"
        schemas[candidate.name] = loaded
    schema = schemas[schema_name]
    try:
        for loaded in schemas.values():
            Draft202012Validator.check_schema(loaded)
    except SchemaError as error:
        raise ContractError(f"Invalid schema {path}: {error.message}") from error
    registry = Registry()
    for name, loaded in schemas.items():
        registry = registry.with_resource(
            f"https://schemas.local/{name}",
            Resource.from_contents(loaded),
        )
    validator = Draft202012Validator(schema, format_checker=FormatChecker(), registry=registry)
    errors: list[str] = []
    for index, record in enumerate(records, start=1):
        normalized = _normalize_record(record, schema)
        for error in sorted(validator.iter_errors(normalized), key=lambda item: list(map(str, item.absolute_path))):
            location = ".".join(str(part) for part in error.absolute_path) or "row"
            errors.append(f"{source}: row {index}, {location}: {error.message}")
    return errors


def _normalize_record(record: Any, schema: dict[str, Any]) -> Any:
    if isinstance(record, list):
        item_schema = schema.get("items", {})
        return [_normalize_record(item, item_schema) for item in record]
    if not isinstance(record, dict):
        return record
    properties = schema.get("properties", {})
    normalized: dict[str, Any] = {}
    for key, value in record.items():
        field_schema = properties.get(key, {})
        allowed_types = field_schema.get("type", [])
        if isinstance(allowed_types, str):
            allowed_types = [allowed_types]
        enum_values = field_schema.get("enum")
        if isinstance(value, str) and value == "":
            if "null" in allowed_types or (enum_values and None in enum_values):
                normalized[key] = None
                continue
        if isinstance(value, str) and allowed_types:
            if "integer" in allowed_types:
                try:
                    value = int(value)
                except ValueError:
                    pass
            elif "number" in allowed_types:
                try:
                    value = float(value)
                except ValueError:
                    pass
            elif "boolean" in allowed_types:
                lowered = value.strip().lower()
                if lowered in {"true", "1", "yes"}:
                    value = True
                elif lowered in {"false", "0", "no"}:
                    value = False
        if isinstance(value, dict):
            normalized[key] = _normalize_record(value, field_schema)
        elif isinstance(value, list):
            item_schema = field_schema.get("items", {})
            normalized[key] = [_normalize_record(item, item_schema) for item in value]
        else:
            normalized[key] = value
    return normalized


def require_valid(records: Iterable[Any], schema_name: str, *, source: str) -> None:
    errors = validate_records(records, schema_name, source=source)
    if errors:
        raise ContractError("\n".join(errors))
