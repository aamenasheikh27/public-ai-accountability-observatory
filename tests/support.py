from __future__ import annotations

import hashlib
import json
from pathlib import Path

from aia_dataset.domains import DOMAINS
from aia_dataset.io import sha256_file, write_csv, write_json


def build_verified_release(root: Path) -> Path:
    release = root / "REL-20261129-012345abcdef"
    release.mkdir(parents=True, exist_ok=True)
    source_id = "SRC-0001"
    assessment_key = "AIA-0001"
    source_fields = (
        "source_id", "official_source_id", "official_source_id_unavailable_reason", "filename",
        "department_name", "assessment_title", "official_url", "official_url_unavailable_reason",
        "file_format", "publication_date", "update_date", "version_label", "raw_sha256",
        "disposition", "disposition_reason", "duplicate_of_source_id", "assessment_key", "notes",
    )
    source = {
        "source_id": source_id,
        "official_source_id": "",
        "official_source_id_unavailable_reason": "No ID published.",
        "filename": "synthetic.pdf",
        "department_name": "Example Department",
        "assessment_title": "Example AIA",
        "official_url": "https://example.gc.ca/aia.pdf",
        "official_url_unavailable_reason": "",
        "file_format": "pdf",
        "publication_date": "2025-01-02",
        "update_date": "",
        "version_label": "1",
        "raw_sha256": hashlib.sha256(b"synthetic immutable source").hexdigest(),
        "disposition": "included",
        "disposition_reason": "",
        "duplicate_of_source_id": "",
        "assessment_key": assessment_key,
        "notes": "",
    }
    write_csv(release / "source_manifest.csv", source_fields, [source])
    metadata_fields = (
        "source_id", "assessment_key", "system_key", "department_key", "department_name",
        "system_name", "assessment_title", "system_purpose", "decision_context",
        "affected_population", "impact_level", "assessment_score", "publication_date",
        "update_date", "version_label", "supersedes_assessment_key", "personal_data_use",
        "human_involvement", "human_override_information", "metadata_reviewed_by",
        "metadata_reviewed_at", "metadata_verification_status", "researcher_notes",
    )
    metadata = {
        "source_id": source_id,
        "assessment_key": assessment_key,
        "system_key": "SYS-0001",
        "department_key": "DEP-0001",
        "department_name": "Example Department",
        "system_name": "Example System",
        "assessment_title": "Example AIA",
        "system_purpose": "Stated purpose.",
        "decision_context": "Supports a decision.",
        "affected_population": "Applicants.",
        "impact_level": "2",
        "assessment_score": "18",
        "publication_date": "2025-01-02",
        "update_date": "",
        "version_label": "1",
        "supersedes_assessment_key": "",
        "personal_data_use": "Personal information is used.",
        "human_involvement": "Human review is described.",
        "human_override_information": "Override is described.",
        "metadata_reviewed_by": "researcher-a",
        "metadata_reviewed_at": "2026-11-29T00:00:00Z",
        "metadata_verification_status": "verified",
        "researcher_notes": "",
    }
    write_csv(release / "assessments.csv", metadata_fields, [metadata])
    states = []
    for field in (
        "department_name", "system_name", "assessment_title", "system_purpose", "decision_context",
        "affected_population", "impact_level", "assessment_score", "publication_date", "update_date",
        "version_label", "personal_data_use", "human_involvement", "human_override_information",
    ):
        value = metadata.get(field, "")
        status = "documented" if value else "unknown"
        states.append({
            "assessment_key": assessment_key,
            "field_name": field,
            "information_status": status,
            "source_id": source_id,
            "source_location": "page:1" if value else "",
            "source_excerpt": f"{field}: {value}" if value else "",
            "claimed_value": value,
            "notes": "" if value else "Not available in synthetic fixture.",
        })
    state_fields = (
        "assessment_key", "field_name", "information_status", "source_id", "source_location",
        "source_excerpt", "claimed_value", "notes",
    )
    write_csv(release / "metadata_field_states.csv", state_fields, states)
    observation_fields = (
        "observation_key", "source_id", "assessment_key", "domain_code", "evidence_status",
        "evidence_quality", "uncertainty_flag", "uncertainty_note", "is_applicable",
        "applicability_note", "reviewed_scope", "researcher_notes", "verification_status",
        "reviewed_by", "reviewed_at",
    )
    status_by_domain = {
        "human_oversight": ("documented", "2", "false", "", "true", "", ""),
        "explanation": ("absent", "0", "false", "", "true", "", ""),
        "appeal_or_recourse": ("not_disclosed", "0", "false", "", "true", "", "Pages 1-2 reviewed."),
        "bias_or_performance_testing": ("unclear", "", "true", "Ambiguous wording.", "true", "", ""),
        "monitoring": ("unknown", "", "true", "Source section is unreadable.", "true", "", ""),
        "privacy_or_data_governance": ("not_applicable", "", "false", "", "false", "No personal-data use.", ""),
        "consultation": ("documented", "1", "false", "", "true", "", ""),
        "peer_review": ("documented", "2", "false", "", "true", "", ""),
    }
    observations = []
    for domain, *_ in DOMAINS:
        status, quality, uncertain, uncertainty_note, applicable, applicability_note, scope = status_by_domain[domain]
        observations.append({
            "observation_key": f"OBS-0001-{domain}",
            "source_id": source_id,
            "assessment_key": assessment_key,
            "domain_code": domain,
            "evidence_status": status,
            "evidence_quality": quality,
            "uncertainty_flag": uncertain,
            "uncertainty_note": uncertainty_note,
            "is_applicable": applicable,
            "applicability_note": applicability_note,
            "reviewed_scope": scope,
            "researcher_notes": "Human-reviewed synthetic fixture.",
            "verification_status": "verified",
            "reviewed_by": "researcher-a",
            "reviewed_at": "2026-11-29T00:00:00Z",
        })
    write_csv(release / "safeguard_evidence.csv", observation_fields, observations)
    write_csv(release / "safeguard_observations.csv", observation_fields, observations)
    excerpt_fields = (
        "excerpt_key", "observation_key", "source_id", "source_url",
        "source_url_unavailable_reason", "source_location", "evidence_excerpt", "excerpt_context",
    )
    excerpts = []
    for index, row in enumerate(observations, start=1):
        if row["evidence_status"] in {"documented", "absent", "unclear"}:
            excerpts.append({
                "excerpt_key": f"EXT-{index:04d}",
                "observation_key": row["observation_key"],
                "source_id": source_id,
                "source_url": source["official_url"],
                "source_url_unavailable_reason": "",
                "source_location": "page:1",
                "evidence_excerpt": f"Synthetic evidence for {row['domain_code']}.",
                "excerpt_context": "",
            })
    write_csv(release / "evidence_excerpts.csv", excerpt_fields, excerpts)
    write_csv(
        release / "assessment_sources.csv",
        ("assessment_key", "source_id", "relationship", "is_primary_source"),
        [{"assessment_key": assessment_key, "source_id": source_id, "relationship": "primary_assessment", "is_primary_source": "true"}],
    )
    write_csv(
        release / "assessment_context.csv",
        ("assessment_key", "system_purpose", "decision_context", "affected_population", "personal_data_use", "human_involvement", "human_override_information"),
        [{
            "assessment_key": assessment_key,
            "system_purpose": metadata["system_purpose"],
            "decision_context": metadata["decision_context"],
            "affected_population": metadata["affected_population"],
            "personal_data_use": metadata["personal_data_use"],
            "human_involvement": metadata["human_involvement"],
            "human_override_information": metadata["human_override_information"],
        }],
    )
    write_csv(
        release / "safeguard_domains.csv",
        ("domain_code", "domain_name", "domain_definition", "sort_order"),
        [{
            "domain_code": code, "domain_name": label, "domain_definition": definition, "sort_order": index,
        } for index, (code, label, definition) in enumerate(DOMAINS, start=1)],
    )
    for name in ("departments.csv", "ai_systems.csv", "independent_review.csv"):
        if name == "departments.csv":
            write_csv(release / name, ("department_key", "department_name", "department_short_name", "department_url"), [{
                "department_key": "DEP-0001", "department_name": "Example Department",
                "department_short_name": None, "department_url": None,
            }])
        elif name == "ai_systems.csv":
            write_csv(release / name, ("system_key", "department_key", "system_name", "system_description", "system_type", "is_ai_supported"), [{
                "system_key": "SYS-0001", "department_key": "DEP-0001", "system_name": "Example System",
                "system_description": "Stated purpose.", "system_type": None, "is_ai_supported": True,
            }])
        else:
            review_fields = (
                "assessment_key", "observation_key", "domain_code", "independent_status",
                "independent_quality", "independent_uncertainty_flag", "independent_is_applicable",
                "source_id", "source_location", "coding_guide_version", "reproducibility_outcome",
                "rationale", "reviewer", "disagreement", "disagreement_resolution", "reviewed_at",
            )
            reviews = [{
                "assessment_key": assessment_key,
                "observation_key": row["observation_key"],
                "domain_code": row["domain_code"],
                "independent_status": row["evidence_status"],
                "independent_quality": row["evidence_quality"],
                "independent_uncertainty_flag": row["uncertainty_flag"],
                "independent_is_applicable": row["is_applicable"],
                "source_id": source_id,
                "source_location": "page:1",
                "coding_guide_version": "0.1.0",
                "reproducibility_outcome": "reproduced",
                "rationale": "Supported by synthetic source text and guide.",
                "reviewer": "researcher-b",
                "disagreement": "",
                "disagreement_resolution": "",
                "reviewed_at": "2026-11-29T00:00:00Z",
            } for row in observations]
            write_csv(release / name, review_fields, reviews)

    artifact_names = [
        "source_manifest.csv", "departments.csv", "ai_systems.csv", "assessments.csv",
        "metadata_field_states.csv", "safeguard_observations.csv", "safeguard_evidence.csv",
        "evidence_excerpts.csv", "assessment_sources.csv", "assessment_context.csv",
        "safeguard_domains.csv", "independent_review.csv",
    ]
    manifest = {
        "release_id": release.name,
        "created_at": "2026-11-29T00:00:00Z",
        "contract_version": "0.1.0",
        "verified": True,
        "raw_sources": [{
            "source_id": source_id, "filename": source["filename"],
            "sha256": source["raw_sha256"], "disposition": "included",
        }],
        "artifacts": [{"path": name, "sha256": sha256_file(release / name)} for name in artifact_names],
        "counts": {
            "source_files": 1, "assessment_versions": 1, "observations": len(observations), "excerpts": len(excerpts),
        },
        "validation": {
            "passed": True, "validator_version": "0.1.0", "completed_at": "2026-11-29T00:00:00Z",
            "report_path": "validation_report.json",
        },
        "researcher_self_review": {
            "reviewer": "researcher-a", "reviewed_at": "2026-11-29T00:00:00Z",
            "methodology_reviewed": True, "evidence_reviewed": True, "provenance_reviewed": True,
        },
        "independent_review": {
            "reviewer_count": 1, "reviewed_observations": len(observations),
            "coding_guide_versions": ["0.1.0"],
        },
        "input_hashes": {"source_manifest.csv": source["raw_sha256"]},
    }
    write_json(release / "verification_manifest.json", manifest)
    write_json(release / "validation_report.json", {"passed": True, "errors": []})
    write_json(release / "self_review.json", {
        "reviewer": "researcher-a",
        "reviewed_at": "2026-11-29T00:00:00Z",
        "methodology_reviewed": True,
        "evidence_reviewed": True,
        "provenance_reviewed": True,
        "notes": "Synthetic test review.",
    })
    return release
