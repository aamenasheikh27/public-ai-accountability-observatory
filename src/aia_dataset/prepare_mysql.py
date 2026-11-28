"""Deterministic MySQL projection preparation for frozen verified releases."""

from __future__ import annotations

from collections import defaultdict
from pathlib import Path
from typing import Any

from .contracts import validate_records
from .domains import DOMAINS
from .io import parse_bool, read_csv, read_json, sha256_file, write_json
from .promote_verified import validate_independent_review
from .validate_dataset import validate_observations


class ImportPreparationError(ValueError):
    """Raised when a verified release cannot be mapped losslessly to Feature 001."""


def _required(value: str, field: str, assessment_key: str) -> str:
    if not value.strip():
        raise ImportPreparationError(
            f"Assessment {assessment_key} has no verified {field}; import would require fabricating a value."
        )
    return value.strip()


def _nullable_rows(rows: list[dict[str, str]], fields: set[str]) -> list[dict[str, Any]]:
    return [
        {key: (None if value == "" and key in fields else value) for key, value in row.items()}
        for row in rows
    ]


def _verify_release(release_dir: Path) -> dict[str, Any]:
    manifest_path = release_dir / "verification_manifest.json"
    if not manifest_path.is_file():
        raise ImportPreparationError(f"Verified release manifest is missing: {manifest_path}")
    manifest = read_json(manifest_path)
    if manifest.get("verified") is not True or manifest.get("validation", {}).get("passed") is not True:
        raise ImportPreparationError("Only validated verified releases may be prepared for MySQL.")
    manifest_errors = validate_records([manifest], "verified-dataset.schema.json", source=str(manifest_path))
    if manifest_errors:
        raise ImportPreparationError("Verified release manifest violates its contract:\n" + "\n".join(manifest_errors))
    for artifact in manifest.get("artifacts", []):
        artifact_path = release_dir / artifact["path"]
        if artifact_path.resolve().parent != release_dir.resolve():
            raise ImportPreparationError(f"Release artifact path escapes its release directory: {artifact['path']!r}")
        if not artifact_path.is_file() or sha256_file(artifact_path) != artifact["sha256"]:
            raise ImportPreparationError(f"Release artifact is missing or changed: {artifact_path}")
    required_artifacts = {
        "source_manifest.csv", "assessments.csv", "metadata_field_states.csv",
        "safeguard_observations.csv", "safeguard_evidence.csv", "evidence_excerpts.csv",
        "independent_review.csv",
    }
    recorded_artifacts = {item["path"] for item in manifest.get("artifacts", [])}
    missing_artifacts = required_artifacts - recorded_artifacts
    if missing_artifacts:
        raise ImportPreparationError(f"Verified release manifest omits required artifacts: {sorted(missing_artifacts)}")
    metadata_rows = read_csv(release_dir / "assessments.csv")
    for row in metadata_rows:
        if row.get("metadata_verification_status") != "verified":
            raise ImportPreparationError(f"Unverified assessment metadata is not importable: {row.get('assessment_key')}")
    observations = read_csv(release_dir / "safeguard_observations.csv")
    evidence = read_csv(release_dir / "safeguard_evidence.csv")
    excerpts = read_csv(release_dir / "evidence_excerpts.csv")
    observation_errors = validate_observations(observations, excerpts, require_verified=True)
    if observation_errors:
        raise ImportPreparationError("Verified release evidence validation failed:\n" + "\n".join(observation_errors))
    for row in evidence:
        if row.get("verification_status") != "verified":
            raise ImportPreparationError(f"Unverified MySQL evidence row is not importable: {row.get('observation_key')}")
    reviews = read_csv(release_dir / "independent_review.csv")
    review_errors = validate_independent_review(observations, reviews)
    if review_errors:
        raise ImportPreparationError("SC-006 release review validation failed:\n" + "\n".join(review_errors))
    return manifest


def build_mysql_records(release_dir: Path) -> dict[str, Any]:
    manifest = _verify_release(release_dir)
    source_files = _nullable_rows(
        read_csv(release_dir / "source_manifest.csv"),
        {
            "official_source_id", "official_source_id_unavailable_reason", "department_name",
            "assessment_title", "official_url", "official_url_unavailable_reason",
            "publication_date", "update_date", "version_label", "disposition_reason",
            "duplicate_of_source_id", "assessment_key", "notes",
        },
    )
    metadata = read_csv(release_dir / "assessments.csv")
    source_by_id = {row["source_id"]: row for row in source_files}
    if not metadata:
        raise ImportPreparationError("Verified release contains no assessment records.")

    departments: dict[str, dict[str, Any]] = {}
    systems: dict[str, dict[str, Any]] = {}
    state_rows = _nullable_rows(
        read_csv(release_dir / "metadata_field_states.csv"),
        {"source_location", "source_excerpt", "claimed_value", "notes"},
    )
    for row in metadata:
        assessment_key = row["assessment_key"]
        department_key = _required(row.get("department_key", ""), "department_key", assessment_key)
        department_name = _required(row.get("department_name", ""), "department name", assessment_key)
        system_key = _required(row.get("system_key", ""), "system_key", assessment_key)
        system_name = _required(row.get("system_name", ""), "system name", assessment_key)
        department = {
            "department_key": department_key,
            "department_name": department_name,
            "department_short_name": None,
            "department_url": None,
        }
        existing_department = departments.get(department_key)
        if existing_department and existing_department["department_name"] != department_name:
            raise ImportPreparationError(f"Conflicting department names for {department_key}.")
        departments[department_key] = department
        system = {
            "system_key": system_key,
            "department_key": department_key,
            "system_name": system_name,
            "system_description": row.get("system_purpose") or None,
            "system_type": None,
            "is_ai_supported": True,
        }
        if system_key in systems and systems[system_key] != system:
            raise ImportPreparationError(f"Conflicting system records for {system_key}.")
        systems[system_key] = system

    superseded = {row["supersedes_assessment_key"] for row in metadata if row.get("supersedes_assessment_key")}
    current_by_system: dict[str, list[str]] = defaultdict(list)
    for row in metadata:
        if row["assessment_key"] not in superseded:
            current_by_system[row["system_key"]].append(row["assessment_key"])
    for system_key, current in current_by_system.items():
        if len(current) > 1:
            raise ImportPreparationError(
                f"System {system_key} has multiple terminal versions {sorted(current)}; "
                "review version lineage before import."
            )

    assessments: list[dict[str, Any]] = []
    contexts: list[dict[str, Any]] = []
    for row in metadata:
        key = row["assessment_key"]
        source = source_by_id.get(row["source_id"], {})
        assessment_url = _required(source.get("official_url", ""), "official URL", key)
        title = _required(row.get("assessment_title", ""), "assessment title", key)
        impact_level = row.get("impact_level", "")
        if impact_level not in {"1", "2", "3", "4", "unknown"}:
            raise ImportPreparationError(f"Assessment {key} has unsupported impact_level {impact_level!r}.")
        assessments.append({
            "assessment_key": key,
            "system_key": row["system_key"],
            "department_key": row["department_key"],
            "assessment_title": title,
            "assessment_url": assessment_url,
            "publication_date": row.get("publication_date") or None,
            "update_date": row.get("update_date") or None,
            "version_number": None,
            "version_label": row.get("version_label") or None,
            "version_date": None,
            "is_current_version": key not in superseded,
            "supersedes_assessment_key": row.get("supersedes_assessment_key") or None,
            "impact_level": impact_level,
            "assessment_score": float(row["assessment_score"]) if row.get("assessment_score") else None,
        })
        contexts.append({
            "assessment_key": key,
            "system_purpose": row.get("system_purpose") or None,
            "decision_context": row.get("decision_context") or None,
            "affected_population": row.get("affected_population") or None,
            "personal_data_use": row.get("personal_data_use") or None,
            "human_involvement": row.get("human_involvement") or None,
            "human_override_information": row.get("human_override_information") or None,
        })

    domain_rows = [{
        "domain_code": code,
        "domain_name": label,
        "domain_definition": definition,
        "sort_order": index,
    } for index, (code, label, definition) in enumerate(DOMAINS, start=1)]
    obs_rows = read_csv(release_dir / "safeguard_evidence.csv")
    evidence: list[dict[str, Any]] = []
    for row in obs_rows:
        if row.get("verification_status") != "verified":
            raise ImportPreparationError(f"Unverified observation is not importable: {row.get('observation_key')}")
        evidence.append({
            "observation_key": row["observation_key"],
            "source_id": row["source_id"],
            "assessment_key": row["assessment_key"],
            "domain_code": row["domain_code"],
            "evidence_status": row["evidence_status"],
            "evidence_quality": int(row["evidence_quality"]) if row.get("evidence_quality") else None,
            "uncertainty_flag": parse_bool(row["uncertainty_flag"], field="uncertainty_flag"),
            "uncertainty_note": row.get("uncertainty_note") or None,
            "is_applicable": parse_bool(row["is_applicable"], field="is_applicable"),
            "applicability_note": row.get("applicability_note") or None,
            "evidence_excerpt": row.get("evidence_excerpt") or None,
            "source_url": row.get("source_url") or None,
            "source_page_or_section": row.get("source_page_or_section") or None,
            "researcher_notes": row.get("researcher_notes") or None,
            "verification_status": "verified",
            "reviewed_by": row["reviewed_by"],
            "reviewed_at": row["reviewed_at"],
        })

    assessment_sources = read_csv(release_dir / "assessment_sources.csv")
    relation_map = {
        "included": ("primary_assessment", True),
        "duplicate_file": ("duplicate_download", False),
        "supplement": ("supplement", False),
        "summary": ("summary", False),
    }
    source_links = []
    for row in assessment_sources:
        source = source_by_id[row["source_id"]]
        relationship, is_primary = relation_map.get(source.get("disposition", ""), ("supplement", False))
        source_links.append({
            "assessment_key": row["assessment_key"],
            "source_id": row["source_id"],
            "relationship": relationship,
            "is_primary_source": is_primary,
        })

    excerpts = _nullable_rows(
        read_csv(release_dir / "evidence_excerpts.csv"),
        {"source_url", "source_url_unavailable_reason", "excerpt_context"},
    )
    for row in excerpts:
        row["source_url"] = row.get("source_url") or None
        row["source_url_unavailable_reason"] = row.get("source_url_unavailable_reason") or None
        row["excerpt_context"] = row.get("excerpt_context") or None

    records: dict[str, Any] = {
        "departments": sorted(departments.values(), key=lambda row: row["department_key"]),
        "ai_systems": sorted(systems.values(), key=lambda row: row["system_key"]),
        "assessments": sorted(assessments, key=lambda row: row["assessment_key"]),
        "safeguard_domains": domain_rows,
        "safeguard_evidence": sorted(evidence, key=lambda row: (row["assessment_key"], row["domain_code"])),
        "source_files": source_files,
        "assessment_sources": sorted(source_links, key=lambda row: (row["assessment_key"], row["source_id"])),
        "assessment_context": sorted(contexts, key=lambda row: row["assessment_key"]),
        "metadata_field_states": state_rows,
        "evidence_excerpts": sorted(excerpts, key=lambda row: row["excerpt_key"]),
    }
    errors = validate_records([records], "mysql-records.schema.json", source="mysql-records.json")
    if errors:
        raise ImportPreparationError("MySQL projection violates its contract:\n" + "\n".join(errors))
    for state in state_rows:
        if state.get("assessment_key") not in {row["assessment_key"] for row in assessments}:
            raise ImportPreparationError(f"Metadata field state references unknown assessment: {state}")
    return records


def prepare_mysql(release_dir: Path) -> tuple[Path, Path]:
    records = build_mysql_records(release_dir)
    output_path = release_dir / "mysql-records.json"
    write_json(output_path, records)
    report_path = release_dir / "mysql-preparation-report.json"
    write_json(report_path, {
        "release_id": read_json(release_dir / "verification_manifest.json")["release_id"],
        "verified_only": True,
        "dry_run": True,
        "field_mapping_validation": "passed",
        "records_sha256": sha256_file(output_path),
        "counts": {name: len(rows) for name, rows in records.items()},
    })
    return output_path, report_path
