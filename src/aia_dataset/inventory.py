"""Immutable-source inventory with persistent project-assigned source IDs."""

from __future__ import annotations

from datetime import date
from pathlib import Path
from typing import Any

from .contracts import validate_records
from .io import read_csv, sha256_file, write_csv

MANIFEST_FIELDS = (
    "source_id",
    "official_source_id",
    "official_source_id_unavailable_reason",
    "filename",
    "department_name",
    "assessment_title",
    "official_url",
    "official_url_unavailable_reason",
    "file_format",
    "publication_date",
    "update_date",
    "version_label",
    "raw_sha256",
    "disposition",
    "disposition_reason",
    "duplicate_of_source_id",
    "assessment_key",
    "notes",
)


def _format(path: Path) -> str:
    suffix = path.suffix.lower().lstrip(".")
    return suffix or "unknown"


def inventory_sources(raw_dir: Path, manifest_path: Path) -> list[dict[str, Any]]:
    if not raw_dir.is_dir():
        raise FileNotFoundError(f"Raw source directory does not exist: {raw_dir}")
    files = sorted((item for item in raw_dir.iterdir() if item.is_file()), key=lambda item: item.name.casefold())
    old_rows = read_csv(manifest_path) if manifest_path.exists() else []
    old_by_name = {row["filename"]: row for row in old_rows}
    if len(old_by_name) != len(old_rows):
        raise ValueError(f"Existing manifest has duplicate filenames: {manifest_path}")
    used_ids = {row.get("source_id", "") for row in old_rows if row.get("source_id")}
    next_id = max(
        (int(value.removeprefix("SRC-")) for value in used_ids if value.startswith("SRC-") and value[4:].isdigit()),
        default=0,
    ) + 1
    result: list[dict[str, Any]] = []
    for path in files:
        previous = old_by_name.get(path.name)
        current_hash = sha256_file(path)
        if previous:
            source_id = previous["source_id"]
            if previous.get("raw_sha256") and previous["raw_sha256"] != current_hash:
                raise ValueError(
                    f"Raw source changed since its manifest hash was recorded: {path.name}. "
                    "The workflow will not replace the original hash."
                )
        else:
            while f"SRC-{next_id:04d}" in used_ids:
                next_id += 1
            source_id = f"SRC-{next_id:04d}"
            used_ids.add(source_id)
            next_id += 1
        values = {field: "" for field in MANIFEST_FIELDS}
        if previous:
            values.update(previous)
        values.update(
            source_id=source_id,
            filename=path.name,
            file_format=_format(path),
            raw_sha256=current_hash,
        )
        if not values.get("official_source_id"):
            values["official_source_id"] = ""
            values["official_source_id_unavailable_reason"] = (
                values.get("official_source_id_unavailable_reason")
                or "Not yet verified by manual source review."
            )
        if not values.get("official_url"):
            values["official_url"] = ""
            values["official_url_unavailable_reason"] = (
                values.get("official_url_unavailable_reason")
                or "Not yet verified from an official publication page."
            )
        if not values.get("disposition"):
            values["disposition"] = "pending_review"
        result.append(values)
    if len(result) != len(files):
        raise ValueError("Inventory did not produce exactly one manifest row per source file.")
    write_csv(manifest_path, MANIFEST_FIELDS, result)
    errors = validate_records(result, "source-manifest.schema.json", source=str(manifest_path))
    if errors:
        raise ValueError("\n".join(errors))
    return result


def validate_manifest(raw_dir: Path, manifest_path: Path) -> list[str]:
    errors: list[str] = []
    if not raw_dir.is_dir():
        return [f"Raw source directory does not exist: {raw_dir}"]
    if not manifest_path.is_file():
        return [f"Source manifest does not exist: {manifest_path}"]
    rows = read_csv(manifest_path)
    errors.extend(validate_records(rows, "source-manifest.schema.json", source=str(manifest_path)))
    raw_files = {item.name: item for item in raw_dir.iterdir() if item.is_file()}
    listed: dict[str, dict[str, str]] = {}
    source_ids: set[str] = set()
    for row in rows:
        filename = row.get("filename", "")
        source_id = row.get("source_id", "")
        if filename in listed:
            errors.append(f"{manifest_path}: duplicate filename {filename!r}")
        listed[filename] = row
        if source_id in source_ids:
            errors.append(f"{manifest_path}: duplicate source_id {source_id!r}")
        source_ids.add(source_id)
        raw_path = raw_files.get(filename)
        if raw_path is None:
            errors.append(f"{manifest_path}: source file is missing: {filename!r}")
            continue
        if row.get("file_format", "").lower() != _format(raw_path):
            errors.append(f"{manifest_path}: format mismatch for {filename!r}")
        if row.get("raw_sha256") != sha256_file(raw_path):
            errors.append(f"{manifest_path}: raw hash changed for {filename!r}")
        if not row.get("official_url") and not row.get("official_url_unavailable_reason"):
            errors.append(f"{manifest_path}: missing official URL or unavailable reason for {filename!r}")
        if not row.get("official_source_id") and not row.get("official_source_id_unavailable_reason"):
            errors.append(f"{manifest_path}: missing official ID or unavailable reason for {filename!r}")
    for filename in sorted(set(raw_files) - set(listed)):
        errors.append(f"{manifest_path}: raw file missing from manifest: {filename!r}")
    for filename in sorted(set(listed) - set(raw_files)):
        errors.append(f"{manifest_path}: manifest file absent from raw directory: {filename!r}")
    return errors


def resolve_date_claims(claims: list[dict[str, Any]]) -> tuple[str | None, list[dict[str, Any]]]:
    """Choose the most recent valid claim for one date field, retaining all claims."""
    valid: list[tuple[date, dict[str, Any]]] = []
    for claim in claims:
        value = claim.get("value")
        if not value:
            continue
        try:
            parsed = date.fromisoformat(str(value))
        except ValueError:
            continue
        valid.append((parsed, claim))
    if not valid:
        return None, claims
    latest = max(item[0] for item in valid)
    return latest.isoformat(), claims
