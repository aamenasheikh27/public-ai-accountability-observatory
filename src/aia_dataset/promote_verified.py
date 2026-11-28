"""Fail-closed promotion of reviewed staging data into immutable releases."""

from __future__ import annotations

import hashlib
import os
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .contracts import validate_records
from .domains import DOMAINS
from .io import read_csv, read_json, sha256_file, write_csv, write_json
from .validate_dataset import validate_staging

MANIFEST_COLUMNS = (
    "source_id", "official_source_id", "official_source_id_unavailable_reason", "filename",
    "department_name", "assessment_title", "official_url", "official_url_unavailable_reason",
    "file_format", "publication_date", "update_date", "version_label", "raw_sha256",
    "disposition", "disposition_reason", "duplicate_of_source_id", "assessment_key", "notes",
)


def validate_independent_review(
    observations: list[dict[str, str]],
    reviews: list[dict[str, str]],
) -> list[str]:
    errors: list[str] = []
    obs_by_key = {row.get("observation_key", ""): row for row in observations}
    domain_reviews: dict[str, set[str]] = {}
    seen: set[str] = set()
    for row_number, review in enumerate(reviews, start=2):
        key = review.get("observation_key", "")
        observation = obs_by_key.get(key)
        if not observation:
            errors.append(f"independent_review.csv: row {row_number} references unknown observation {key!r}")
            continue
        if key in seen:
            errors.append(f"independent_review.csv: duplicate observation review {key!r}")
        seen.add(key)
        domain = review.get("domain_code", "")
        if domain != observation.get("domain_code"):
            errors.append(f"independent_review.csv: row {row_number} domain does not match observation {key!r}")
        if review.get("assessment_key") != observation.get("assessment_key"):
            errors.append(f"independent_review.csv: row {row_number} assessment key does not match observation {key!r}")
        domain_reviews.setdefault(domain, set()).add(key)
        if not review.get("reviewer", "").strip() or review.get("reviewer") == observation.get("reviewed_by"):
            errors.append(f"independent_review.csv: reviewer must be identified and distinct for {key!r}")
        for field in ("source_id", "source_location", "coding_guide_version", "rationale", "reviewed_at"):
            if not review.get(field, "").strip():
                errors.append(f"independent_review.csv: row {row_number} missing {field}")
        if review.get("source_id") != observation.get("source_id"):
            errors.append(f"independent_review.csv: source_id mismatch for {key!r}")
        if review.get("reproducibility_outcome") != "reproduced":
            errors.append(f"independent_review.csv: coding decision was not reproducible for {key!r}")
        expected = (
            observation.get("evidence_status"),
            observation.get("evidence_quality") or "",
            observation.get("is_applicable"),
        )
        actual = (
            review.get("independent_status"),
            review.get("independent_quality") or "",
            review.get("independent_is_applicable"),
        )
        if expected != actual:
            if not review.get("disagreement", "").strip() or not review.get("disagreement_resolution", "").strip():
                errors.append(f"independent_review.csv: disagreement for {key!r} must be documented and resolved")
    if len(observations) < len(DOMAINS):
        required_keys = {row.get("observation_key", "") for row in observations}
        missing = required_keys - seen
        if missing:
            errors.append(f"independent_review.csv: SC-006 requires review of all observations; missing {sorted(missing)}")
    else:
        missing_domains = set(row[0] for row in DOMAINS) - set(domain_reviews)
        if missing_domains:
            errors.append(f"independent_review.csv: SC-006 sample missing domains {sorted(missing_domains)}")
    return errors


def _copy_if_exists(source: Path, target: Path) -> None:
    if source.is_file():
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)


def promote(
    staging_dir: Path,
    raw_dir: Path,
    verified_dir: Path,
    *,
    validator_version: str = "0.1.0",
) -> Path:
    errors = validate_staging(staging_dir, raw_dir, require_verified=True)
    review_path = staging_dir / "independent_review.csv"
    observations = read_csv(staging_dir / "safeguard_observations.csv") if (staging_dir / "safeguard_observations.csv").is_file() else []
    reviews = read_csv(review_path) if review_path.is_file() else []
    if not review_path.is_file():
        errors.append(f"Required SC-006 review file is missing: {review_path}")
    errors.extend(validate_independent_review(observations, reviews))
    self_review_path = staging_dir / "self_review.json"
    if not self_review_path.is_file():
        errors.append(f"Required researcher methodology/provenance self-review is missing: {self_review_path}")
        self_review: dict[str, Any] = {}
    else:
        self_review = read_json(self_review_path)
        for field in ("reviewer", "reviewed_at", "methodology_reviewed", "evidence_reviewed", "provenance_reviewed"):
            if not self_review.get(field):
                errors.append(f"{self_review_path}: missing or incomplete {field}")
    if errors:
        raise ValueError("Verified promotion blocked:\n" + "\n".join(errors))

    source_rows = read_csv(staging_dir / "source_manifest.csv")
    metadata_rows = read_csv(staging_dir / "assessments.csv")
    staged_departments = {
        row.get("department_key", ""): row
        for row in read_csv(staging_dir / "departments.csv")
        if row.get("department_key")
    }
    staged_systems = {
        row.get("system_key", ""): row
        for row in read_csv(staging_dir / "ai_systems.csv")
        if row.get("system_key")
    }
    evidence_rows = read_csv(staging_dir / "safeguard_observations.csv")
    excerpt_rows = read_csv(staging_dir / "evidence_excerpts.csv")
    input_hashes = {
        str(path.name): sha256_file(path)
        for path in sorted(staging_dir.iterdir(), key=lambda item: item.name)
        if path.is_file() and path.name not in {"extraction_manifest.json"}
    }
    release_fingerprint = hashlib.sha256(
        "".join(f"{name}:{digest}\n" for name, digest in sorted(input_hashes.items())).encode("utf-8")
    ).hexdigest()
    date_prefix = datetime.now(timezone.utc).strftime("%Y%m%d")
    release_id = f"REL-{date_prefix}-{release_fingerprint[:12]}"
    release_target = verified_dir / "releases" / release_id
    if release_target.exists():
        raise FileExistsError(f"Release already exists and is immutable: {release_target}")
    release_path = release_target.with_name(f".{release_id}.{os.getpid()}.tmp")
    if release_path.exists():
        raise FileExistsError(f"Temporary release path already exists: {release_path}")
    release_path.mkdir(parents=True)

    for filename in (
        "source_manifest.csv",
        "assessments.csv",
        "metadata_field_states.csv",
        "safeguard_observations.csv",
        "evidence_excerpts.csv",
        "independent_review.csv",
    ):
        _copy_if_exists(staging_dir / filename, release_path / filename)

    departments: dict[str, dict[str, Any]] = {}
    systems: dict[str, dict[str, Any]] = {}
    for row in metadata_rows:
        department_key = row.get("department_key", "")
        system_key = row.get("system_key", "")
        department_name = row.get("department_name", "")
        system_name = row.get("system_name", "")
        department_source = staged_departments.get(department_key, {})
        system_source = staged_systems.get(system_key, {})
        department = {
            "department_key": department_key,
            "department_name": department_name,
            "department_short_name": department_source.get("department_short_name", ""),
            "department_url": department_source.get("department_url", ""),
        }
        system = {
            "system_key": system_key,
            "department_key": department_key,
            "system_name": system_name,
            "system_description": system_source.get("system_description") or row.get("system_purpose", ""),
            "system_type": system_source.get("system_type", ""),
            "is_ai_supported": system_source.get("is_ai_supported", "true"),
        }
        if department_key in departments and departments[department_key] != department:
            raise ValueError(f"Conflicting staged department projection for {department_key}.")
        if system_key in systems and systems[system_key] != system:
            raise ValueError(f"Conflicting staged system projection for {system_key}.")
        departments[department_key] = department
        systems[system_key] = system
    department_rows = sorted(departments.values(), key=lambda row: row["department_key"])
    system_rows = sorted(systems.values(), key=lambda row: row["system_key"])
    for schema_name, rows, label in (
        ("department.schema.json", department_rows, "verified/departments.csv"),
        ("ai-system.schema.json", system_rows, "verified/ai_systems.csv"),
    ):
        errors = validate_records(rows, schema_name, source=label)
        if errors:
            shutil.rmtree(release_path)
            raise ValueError("Verified release projection is invalid:\n" + "\n".join(errors))
    write_csv(
        release_path / "departments.csv",
        ("department_key", "department_name", "department_short_name", "department_url"),
        department_rows,
    )
    write_csv(
        release_path / "ai_systems.csv",
        ("system_key", "department_key", "system_name", "system_description", "system_type", "is_ai_supported"),
        system_rows,
    )

    assessment_sources = []
    relationship_by_disposition = {
        "included": "primary_assessment",
        "duplicate_file": "duplicate_download",
        "supplement": "supplement",
        "summary": "summary",
    }
    for row in source_rows:
        if row.get("assessment_key"):
            assessment_sources.append({
                "assessment_key": row["assessment_key"],
                "source_id": row["source_id"],
                "relationship": relationship_by_disposition.get(row.get("disposition", ""), "supplement"),
                "is_primary_source": row.get("disposition") == "included",
            })
    write_csv(
        release_path / "assessment_sources.csv",
        ("assessment_key", "source_id", "relationship", "is_primary_source"),
        sorted(assessment_sources, key=lambda row: (row["assessment_key"], row["source_id"])),
    )
    contexts = [{
        "assessment_key": row["assessment_key"],
        "system_purpose": row.get("system_purpose", ""),
        "decision_context": row.get("decision_context", ""),
        "affected_population": row.get("affected_population", ""),
        "personal_data_use": row.get("personal_data_use", ""),
        "human_involvement": row.get("human_involvement", ""),
        "human_override_information": row.get("human_override_information", ""),
    } for row in metadata_rows]
    write_csv(
        release_path / "assessment_context.csv",
        ("assessment_key", "system_purpose", "decision_context", "affected_population", "personal_data_use", "human_involvement", "human_override_information"),
        sorted(contexts, key=lambda row: row["assessment_key"]),
    )
    domain_rows = [{
        "domain_code": code,
        "domain_name": label,
        "domain_definition": definition,
        "sort_order": index,
    } for index, (code, label, definition) in enumerate(DOMAINS, start=1)]
    write_csv(release_path / "safeguard_domains.csv", ("domain_code", "domain_name", "domain_definition", "sort_order"), domain_rows)

    excerpt_by_observation: dict[str, list[dict[str, str]]] = {}
    for excerpt in excerpt_rows:
        excerpt_by_observation.setdefault(excerpt["observation_key"], []).append(excerpt)
    manifest_by_source = {row["source_id"]: row for row in source_rows}
    evidence_projection = []
    for row in evidence_rows:
        excerpts_for_row = excerpt_by_observation.get(row["observation_key"], [])
        primary = excerpts_for_row[0] if excerpts_for_row else {}
        source = manifest_by_source.get(row["source_id"], {})
        evidence_projection.append({
            **row,
            "evidence_excerpt": primary.get("evidence_excerpt", ""),
            "source_url": primary.get("source_url") or source.get("official_url", ""),
            "source_page_or_section": primary.get("source_location", ""),
        })
    evidence_columns = (
        "observation_key", "source_id", "assessment_key", "domain_code", "evidence_status",
        "evidence_quality", "uncertainty_flag", "uncertainty_note", "is_applicable",
        "applicability_note", "evidence_excerpt", "source_url", "source_page_or_section",
        "researcher_notes", "verification_status", "reviewed_by", "reviewed_at",
    )
    write_csv(
        release_path / "safeguard_evidence.csv",
        evidence_columns,
        sorted(evidence_projection, key=lambda row: (row["assessment_key"], row["domain_code"])),
    )

    artifact_names = [
        "source_manifest.csv", "departments.csv", "ai_systems.csv", "assessments.csv",
        "assessment_sources.csv", "assessment_context.csv", "metadata_field_states.csv",
        "safeguard_domains.csv", "safeguard_observations.csv", "safeguard_evidence.csv", "evidence_excerpts.csv",
        "independent_review.csv",
    ]
    artifacts = [
        {"path": name, "sha256": sha256_file(release_path / name)}
        for name in artifact_names if (release_path / name).is_file()
    ]
    manifest = {
        "release_id": release_id,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "contract_version": "0.1.0",
        "verified": True,
        "raw_sources": sorted([
            {
                "source_id": row["source_id"],
                "filename": row["filename"],
                "sha256": row["raw_sha256"],
                "disposition": row["disposition"],
            }
            for row in source_rows
        ], key=lambda row: row["source_id"]),
        "artifacts": artifacts,
        "counts": {
            "source_files": len(source_rows),
            "assessment_versions": len(metadata_rows),
            "observations": len(evidence_rows),
            "excerpts": len(excerpt_rows),
        },
        "validation": {
            "passed": True,
            "validator_version": validator_version,
            "completed_at": datetime.now(timezone.utc).isoformat(),
            "report_path": "validation_report.json",
        },
        "researcher_self_review": self_review,
        "independent_review": {
            "reviewer_count": len({row.get("reviewer") for row in reviews}),
            "reviewed_observations": len(reviews),
            "coding_guide_versions": sorted({row.get("coding_guide_version", "") for row in reviews}),
        },
        "input_hashes": input_hashes,
    }
    manifest_errors = validate_records([manifest], "verified-dataset.schema.json", source="verification_manifest.json")
    if manifest_errors:
        shutil.rmtree(release_path)
        raise ValueError("Generated release manifest violates its contract:\n" + "\n".join(manifest_errors))
    write_json(release_path / "verification_manifest.json", manifest)
    write_json(release_path / "validation_report.json", {
        "passed": True,
        "validator_version": validator_version,
        "errors": [],
    })
    release_path.replace(release_target)
    return release_target
