"""Fail-closed structural, provenance, and evidence-rule validation."""

from __future__ import annotations

from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
from typing import Any

from .contracts import validate_records
from .domains import DOMAIN_CODES, EVIDENCE_STATUSES
from .io import parse_bool, parse_nullable_int, read_csv
from .inventory import validate_manifest

SCHEMAS = {
    "assessments.csv": "assessment.schema.json",
    "metadata_field_states.csv": "metadata-field-state.schema.json",
    "safeguard_observations.csv": "safeguard-observation.schema.json",
    "evidence_excerpts.csv": "evidence-excerpt.schema.json",
}


def _read_optional(path: Path) -> list[dict[str, str]]:
    return read_csv(path) if path.is_file() else []


def _unique(errors: list[str], rows: list[dict[str, str]], field: str, label: str, *, nonblank: bool = True) -> None:
    seen: set[str] = set()
    for index, row in enumerate(rows, start=2):
        value = row.get(field, "")
        if nonblank and not value:
            errors.append(f"{label}: row {index} has blank {field}")
        if value and value in seen:
            errors.append(f"{label}: duplicate {field} {value!r} at row {index}")
        seen.add(value)


def validate_observations(
    observations: list[dict[str, str]],
    excerpts: list[dict[str, str]],
    *,
    require_verified: bool = False,
) -> list[str]:
    errors: list[str] = []
    excerpt_groups: dict[str, list[dict[str, str]]] = defaultdict(list)
    excerpt_keys: set[str] = set()
    excerpt_signatures: set[tuple[str, str, str, str]] = set()
    for row_number, excerpt in enumerate(excerpts, start=2):
        key = excerpt.get("excerpt_key", "")
        if not key or key in excerpt_keys:
            errors.append(f"evidence_excerpts.csv: row {row_number} has missing or duplicate excerpt_key {key!r}")
        excerpt_keys.add(key)
        observation_key = excerpt.get("observation_key", "")
        if not observation_key:
            errors.append(f"evidence_excerpts.csv: row {row_number} has blank observation_key")
        excerpt_groups[observation_key].append(excerpt)
        signature = (
            observation_key,
            excerpt.get("source_id", ""),
            excerpt.get("source_location", ""),
            excerpt.get("evidence_excerpt", ""),
        )
        if signature in excerpt_signatures:
            errors.append(f"evidence_excerpts.csv: duplicate excerpt for observation {observation_key!r}")
        excerpt_signatures.add(signature)

    observation_keys: set[str] = set()
    assessment_domains: set[tuple[str, str]] = set()
    domain_counts: dict[str, set[str]] = defaultdict(set)
    for row_number, row in enumerate(observations, start=2):
        observation_key = row.get("observation_key", "")
        assessment_key = row.get("assessment_key", "")
        status = row.get("evidence_status", "")
        domain = row.get("domain_code", "")
        if not observation_key or observation_key in observation_keys:
            errors.append(f"safeguard_observations.csv: row {row_number} has missing or duplicate observation_key {observation_key!r}")
        observation_keys.add(observation_key)
        pair = (assessment_key, domain)
        if pair in assessment_domains:
            errors.append(f"safeguard_observations.csv: duplicate assessment/domain pair {pair!r}")
        assessment_domains.add(pair)
        domain_counts[assessment_key].add(domain)
        if status not in EVIDENCE_STATUSES:
            errors.append(f"safeguard_observations.csv: row {row_number} has invalid evidence_status {status!r}")
            continue
        if domain not in DOMAIN_CODES:
            errors.append(f"safeguard_observations.csv: row {row_number} has invalid domain_code {domain!r}")
        try:
            quality = parse_nullable_int(row.get("evidence_quality"), field="evidence_quality")
            uncertain = parse_bool(row.get("uncertainty_flag"), field="uncertainty_flag")
            applicable = parse_bool(row.get("is_applicable"), field="is_applicable")
        except ValueError as error:
            errors.append(f"safeguard_observations.csv: row {row_number}: {error}")
            continue
        if quality not in (None, 0, 1, 2):
            errors.append(f"safeguard_observations.csv: row {row_number} has invalid evidence_quality {quality!r}")
        if status == "documented" and quality not in (1, 2):
            errors.append(f"safeguard_observations.csv: row {row_number} documented status requires quality 1 or 2")
        if status in {"absent", "not_disclosed"} and quality != 0:
            errors.append(f"safeguard_observations.csv: row {row_number} {status} status requires quality 0")
        if status in {"unclear", "unknown"}:
            if quality is not None:
                errors.append(f"safeguard_observations.csv: row {row_number} {status} status requires NULL quality")
            if not uncertain or not row.get("uncertainty_note", "").strip():
                errors.append(f"safeguard_observations.csv: row {row_number} {status} requires uncertainty=true and a note")
        if status == "not_applicable":
            if quality is not None:
                errors.append(f"safeguard_observations.csv: row {row_number} not_applicable requires NULL quality")
            if applicable or not row.get("applicability_note", "").strip():
                errors.append(f"safeguard_observations.csv: row {row_number} not_applicable requires applicable=false and a rationale")
        elif not applicable:
            errors.append(f"safeguard_observations.csv: row {row_number} only not_applicable may have applicable=false")
        if uncertain and not row.get("uncertainty_note", "").strip():
            errors.append(f"safeguard_observations.csv: row {row_number} uncertainty=true requires an explanatory note")
        linked_excerpts = excerpt_groups.get(observation_key, [])
        if status == "not_disclosed" and not row.get("reviewed_scope", "").strip():
            errors.append(f"safeguard_observations.csv: row {row_number} not_disclosed requires reviewed_scope")
        if status in {"documented", "absent", "unclear"} and not linked_excerpts:
            errors.append(f"safeguard_observations.csv: row {row_number} {status} requires at least one source excerpt")
        if require_verified:
            if row.get("verification_status") != "verified":
                errors.append(f"safeguard_observations.csv: row {row_number} is not human-verified")
            if not row.get("reviewed_by", "").strip() or not row.get("reviewed_at", "").strip():
                errors.append(f"safeguard_observations.csv: row {row_number} lacks reviewer attribution/timestamp")
    for assessment_key, codes in domain_counts.items():
        if codes != set(DOMAIN_CODES):
            errors.append(
                f"safeguard_observations.csv: assessment {assessment_key!r} must have exactly the eight canonical domains; "
                f"found {sorted(codes)}"
            )
    for observation_key in excerpt_groups:
        if observation_key not in observation_keys:
            errors.append(f"evidence_excerpts.csv: orphan excerpt group for observation {observation_key!r}")
    return errors


def validate_staging(
    staging_dir: Path,
    raw_dir: Path,
    *,
    require_verified: bool = False,
) -> list[str]:
    errors = validate_manifest(raw_dir, staging_dir / "source_manifest.csv")
    files = {path.name: path for path in staging_dir.iterdir() if path.is_file()}
    records: dict[str, list[dict[str, str]]] = {}
    for filename, schema in SCHEMAS.items():
        path = files.get(filename)
        rows = read_csv(path) if path else []
        records[filename] = rows
        if path:
            errors.extend(validate_records(rows, schema, source=str(path)))
        elif require_verified:
            errors.append(f"Required data file is missing: {staging_dir / filename}")

    source_rows = _read_optional(staging_dir / "source_manifest.csv")
    source_ids = {row.get("source_id", "") for row in source_rows}
    for row_number, row in enumerate(source_rows, start=2):
        if row.get("disposition") == "included" and not row.get("assessment_key"):
            errors.append(f"source_manifest.csv: row {row_number} includes a source without an assessment_key")
        duplicate_of = row.get("duplicate_of_source_id", "")
        if duplicate_of and duplicate_of not in source_ids:
            errors.append(f"source_manifest.csv: row {row_number} references unknown duplicate source_id {duplicate_of!r}")
        if duplicate_of and duplicate_of == row.get("source_id"):
            errors.append(f"source_manifest.csv: row {row_number} cannot be a duplicate of itself")
    assessment_rows = records["assessments.csv"]
    _unique(errors, assessment_rows, "assessment_key", "assessments.csv")
    assessment_keys = {row.get("assessment_key", "") for row in assessment_rows}
    for filename, rows, key_name in (
        ("assessments.csv", assessment_rows, "source_id"),
        ("metadata_field_states.csv", records["metadata_field_states.csv"], "source_id"),
        ("safeguard_observations.csv", records["safeguard_observations.csv"], "source_id"),
    ):
        for row_number, row in enumerate(rows, start=2):
            if row.get(key_name) not in source_ids:
                errors.append(f"{filename}: row {row_number} references unknown source_id {row.get(key_name)!r}")
            if filename != "assessments.csv" and row.get("assessment_key") not in assessment_keys:
                errors.append(f"{filename}: row {row_number} references unknown assessment_key {row.get('assessment_key')!r}")

    metadata_by_key = {row.get("assessment_key", ""): row for row in assessment_rows}
    identity_index: dict[tuple[str, str, str], str] = {}
    supersedes: dict[str, str] = {}
    for row_number, row in enumerate(assessment_rows, start=2):
        identity = (
            row.get("system_key", "").casefold(),
            row.get("assessment_title", "").strip().casefold(),
            row.get("version_label", "").strip().casefold(),
        )
        if all(identity) and identity in identity_index and identity_index[identity] != row.get("assessment_key"):
            errors.append(
                f"assessments.csv: duplicate assessment identity on rows for keys "
                f"{identity_index[identity]!r} and {row.get('assessment_key')!r}"
            )
        elif all(identity):
            identity_index[identity] = row.get("assessment_key", "")
        predecessor = row.get("supersedes_assessment_key", "")
        if predecessor:
            if predecessor not in assessment_keys:
                errors.append(f"assessments.csv: row {row_number} supersedes unknown assessment {predecessor!r}")
            elif metadata_by_key.get(predecessor, {}).get("system_key") != row.get("system_key"):
                errors.append(f"assessments.csv: row {row_number} links a version from a different system")
            supersedes[row.get("assessment_key", "")] = predecessor
        if require_verified and row.get("metadata_verification_status") != "verified":
            errors.append(f"assessments.csv: row {row_number} is not human-verified")

    for key in supersedes:
        visited: set[str] = set()
        current = key
        while current in supersedes:
            if current in visited:
                errors.append(f"assessments.csv: version lineage cycle includes {current!r}")
                break
            visited.add(current)
            current = supersedes[current]

    state_rows = records["metadata_field_states.csv"]
    expected_fields = {
        "department_name", "system_name", "assessment_title", "system_purpose",
        "decision_context", "affected_population", "impact_level", "assessment_score",
        "publication_date", "update_date", "version_label", "personal_data_use",
        "human_involvement", "human_override_information",
    }
    state_groups: dict[tuple[str, str], list[dict[str, str]]] = defaultdict(list)
    for row in state_rows:
        state_groups[(row.get("assessment_key", ""), row.get("field_name", ""))].append(row)
    if require_verified:
        for assessment_key in assessment_keys:
            present = {field for (key, field) in state_groups if key == assessment_key}
            missing = expected_fields - present
            if missing:
                errors.append(f"metadata_field_states.csv: {assessment_key} missing field states {sorted(missing)}")
    for assessment_key, field_name in sorted(state_groups):
        if field_name not in {"publication_date", "update_date"}:
            continue
        claims = state_groups[(assessment_key, field_name)]
        values: list[date] = []
        for claim in claims:
            if claim.get("information_status") != "documented" or not claim.get("claimed_value"):
                if claim.get("information_status") == "documented" and not claim.get("claimed_value"):
                    errors.append(
                        f"metadata_field_states.csv: documented {field_name} claim for {assessment_key} "
                        "needs a verifiable claimed_value"
                    )
                continue
            try:
                values.append(date.fromisoformat(claim["claimed_value"]))
            except ValueError:
                errors.append(
                    f"metadata_field_states.csv: invalid {field_name} claim "
                    f"{claim.get('claimed_value')!r} for {assessment_key}"
                )
        canonical = metadata_by_key.get(assessment_key, {}).get(field_name, "")
        if values:
            expected_date = max(values).isoformat()
            if canonical != expected_date:
                errors.append(
                    f"assessments.csv: {assessment_key} {field_name} must be latest verifiable claim "
                    f"{expected_date}, got {canonical or 'NULL'}"
                )
        elif canonical:
            errors.append(
                f"assessments.csv: {assessment_key} {field_name} must be NULL when no claim is verifiable"
            )
        elif not any(claim.get("notes", "").strip() for claim in claims):
            errors.append(
                f"metadata_field_states.csv: {assessment_key} {field_name} needs a reason when no date is verifiable"
            )
        if len(set(values)) > 1:
            for claim in claims:
                if claim.get("information_status") == "documented" and not claim.get("notes", "").strip():
                    errors.append(
                        f"metadata_field_states.csv: conflicting {field_name} claim for {assessment_key} "
                        "needs a resolution note"
                    )

    if require_verified:
        included_keys = {
            row.get("assessment_key", "")
            for row in source_rows
            if row.get("disposition") == "included" and row.get("assessment_key")
        }
        for key in sorted(included_keys - assessment_keys):
            errors.append(f"source_manifest.csv: included assessment {key!r} has no metadata row")
        for key in sorted(assessment_keys - included_keys):
            errors.append(f"assessments.csv: assessment {key!r} has no included source manifest row")
        observation_assessment_keys = {
            row.get("assessment_key", "") for row in records["safeguard_observations.csv"]
        }
        for key in sorted(included_keys - observation_assessment_keys):
            errors.append(f"safeguard_observations.csv: included assessment {key!r} has no observations")
        for row_number, row in enumerate(source_rows, start=2):
            if row.get("disposition") == "pending_review":
                errors.append(f"source_manifest.csv: row {row_number} still has pending disposition")

    errors.extend(validate_observations(
        records["safeguard_observations.csv"],
        records["evidence_excerpts.csv"],
        require_verified=require_verified,
    ))
    excerpt_source_ids = {row.get("source_id", "") for row in source_rows}
    for row_number, excerpt in enumerate(records["evidence_excerpts.csv"], start=2):
        if excerpt.get("source_id") not in excerpt_source_ids:
            errors.append(f"evidence_excerpts.csv: row {row_number} references unknown source_id {excerpt.get('source_id')!r}")
        source_row = next((item for item in source_rows if item.get("source_id") == excerpt.get("source_id")), None)
        if source_row and excerpt.get("source_url") and excerpt.get("source_url") != source_row.get("official_url"):
            errors.append(f"evidence_excerpts.csv: row {row_number} URL differs from source manifest")
        if not excerpt.get("source_url") and not excerpt.get("source_url_unavailable_reason"):
            errors.append(f"evidence_excerpts.csv: row {row_number} needs a source URL or unavailable reason")
    return errors
