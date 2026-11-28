from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from aia_dataset.inventory import inventory_sources, resolve_date_claims
from aia_dataset.io import read_csv, write_csv
from aia_dataset.validate_dataset import validate_observations, validate_staging
from support import build_verified_release


class ValidateDatasetTests(unittest.TestCase):
    def _staging_fixture(self, root: Path) -> tuple[Path, Path]:
        raw_dir = root / "raw"
        raw_dir.mkdir()
        (raw_dir / "synthetic.pdf").write_bytes(b"synthetic immutable source")
        staging_dir = build_verified_release(root / "staging")
        return staging_dir, raw_dir

    def test_date_resolution_keeps_null_when_no_claim_is_verifiable(self) -> None:
        canonical, claims = resolve_date_claims([
            {"value": "not-a-date", "source_id": "SRC-0001"},
            {"value": None, "source_id": "SRC-0002"},
        ])
        self.assertIsNone(canonical)
        self.assertEqual(len(claims), 2)

    def test_date_resolution_chooses_latest_verifiable_claim(self) -> None:
        claims = [
            {"value": "2024-01-01", "source_id": "SRC-0001"},
            {"value": "2025-03-04", "source_id": "SRC-0002"},
        ]
        canonical, retained = resolve_date_claims(claims)
        self.assertEqual(canonical, "2025-03-04")
        self.assertEqual(retained, claims)

    def test_every_evidence_status_has_separate_quality_rules(self) -> None:
        excerpt = {
            "excerpt_key": "EXT-0001",
            "observation_key": "OBS-0001-human_oversight",
            "source_id": "SRC-0001",
            "source_location": "page:1",
            "evidence_excerpt": "The human can review the output.",
        }
        cases = [
            ("documented", "2", "false", "", "true", "", "", [excerpt]),
            ("absent", "0", "false", "", "true", "", "", [excerpt]),
            ("not_disclosed", "0", "false", "", "true", "", "pages 1-2 reviewed", []),
            ("unclear", "", "true", "Ambiguous wording.", "true", "", "", [excerpt]),
            ("unknown", "", "true", "Text is unavailable.", "true", "", "", []),
            ("not_applicable", "", "false", "", "false", "No personal data is used.", "", []),
        ]
        for status, quality, uncertain, uncertainty_note, applicable, applicability_note, scope, excerpts in cases:
            observation = {
                "observation_key": "OBS-0001-human_oversight",
                "assessment_key": "AIA-0001",
                "source_id": "SRC-0001",
                "domain_code": "human_oversight",
                "evidence_status": status,
                "evidence_quality": quality,
                "uncertainty_flag": uncertain,
                "uncertainty_note": uncertainty_note,
                "is_applicable": applicable,
                "applicability_note": applicability_note,
                "reviewed_scope": scope,
            }
            errors = validate_observations([observation], excerpts)
            if status in {"documented", "absent", "not_disclosed", "unclear", "unknown", "not_applicable"}:
                # This validator also checks the eight-domain cardinality; use its status-specific diagnostics.
                self.assertFalse(any("requires quality" in error or "requires NULL quality" in error for error in errors), errors)
        invalid = {
            "observation_key": "OBS-0001-human_oversight",
            "assessment_key": "AIA-0001",
            "source_id": "SRC-0001",
            "domain_code": "human_oversight",
            "evidence_status": "unknown",
            "evidence_quality": "0",
            "uncertainty_flag": "true",
            "uncertainty_note": "Unavailable.",
            "is_applicable": "true",
            "applicability_note": "",
            "reviewed_scope": "",
        }
        self.assertTrue(any("requires NULL quality" in error for error in validate_observations([invalid], [])))

    def test_duplicate_assessment_domain_is_reported(self) -> None:
        row = {
            "observation_key": "OBS-0001-human_oversight",
            "assessment_key": "AIA-0001",
            "source_id": "SRC-0001",
            "domain_code": "human_oversight",
            "evidence_status": "not_disclosed",
            "evidence_quality": "0",
            "uncertainty_flag": "false",
            "uncertainty_note": "",
            "is_applicable": "true",
            "applicability_note": "",
            "reviewed_scope": "pages 1-2",
        }
        duplicate = dict(row, observation_key="OBS-0002-human_oversight")
        errors = validate_observations([row, duplicate], [])
        self.assertTrue(any("duplicate assessment/domain" in error for error in errors))

    def test_manifest_reports_duplicate_source_and_missing_url_reason(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            staging, raw_dir = self._staging_fixture(root)
            manifest_path = staging / "source_manifest.csv"
            rows = read_csv(manifest_path)
            rows.append(dict(rows[0]))
            rows[0]["official_url"] = ""
            rows[0]["official_url_unavailable_reason"] = ""
            write_csv(manifest_path, tuple(rows[0]), rows)
            errors = validate_staging(staging, raw_dir, require_verified=True)
            self.assertTrue(any("duplicate source_id" in error for error in errors), errors)
            self.assertTrue(any("official URL or unavailable reason" in error for error in errors), errors)
            rows[0]["source_id"] = ""
            write_csv(manifest_path, tuple(rows[0]), rows)
            errors = validate_staging(staging, raw_dir, require_verified=True)
            self.assertTrue(any("source_id" in error and "does not match" in error for error in errors), errors)

    def test_staging_rejects_orphan_source_and_version_references(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            staging, raw_dir = self._staging_fixture(root)
            observation_path = staging / "safeguard_observations.csv"
            observations = read_csv(observation_path)
            observations[0]["source_id"] = "SRC-9999"
            write_csv(observation_path, tuple(observations[0]), observations)
            errors = validate_staging(staging, raw_dir, require_verified=True)
            self.assertTrue(any("unknown source_id" in error for error in errors), errors)

        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            staging, raw_dir = self._staging_fixture(root)
            assessment_path = staging / "assessments.csv"
            assessments = read_csv(assessment_path)
            assessments[0]["supersedes_assessment_key"] = "AIA-9999"
            write_csv(assessment_path, tuple(assessments[0]), assessments)
            errors = validate_staging(staging, raw_dir, require_verified=True)
            self.assertTrue(any("supersedes unknown assessment" in error for error in errors), errors)

    def test_staging_rejects_duplicate_assessment_identity(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            staging, raw_dir = self._staging_fixture(root)
            assessment_path = staging / "assessments.csv"
            assessments = read_csv(assessment_path)
            duplicate = dict(assessments[0], assessment_key="AIA-0002")
            assessments.append(duplicate)
            write_csv(assessment_path, tuple(assessments[0]), assessments)
            errors = validate_staging(staging, raw_dir, require_verified=True)
            self.assertTrue(any("duplicate assessment identity" in error for error in errors), errors)
