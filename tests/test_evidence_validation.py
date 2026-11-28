from __future__ import annotations

import unittest

from aia_dataset.domains import DOMAINS
from aia_dataset.validate_dataset import validate_observations


class EvidenceValidationTests(unittest.TestCase):
    def test_all_status_values_and_cardinality_are_valid(self) -> None:
        statuses = [
            ("documented", "2", "false", "", "true", "", ""),
            ("absent", "0", "false", "", "true", "", ""),
            ("not_disclosed", "0", "false", "", "true", "", "pages 1-3 reviewed"),
            ("unclear", "", "true", "Ambiguous evidence.", "true", "", ""),
            ("unknown", "", "true", "Source is inaccessible.", "true", "", ""),
            ("not_applicable", "", "false", "", "false", "No relevant data use.", ""),
            ("documented", "1", "false", "", "true", "", ""),
            ("documented", "2", "false", "", "true", "", ""),
        ]
        observations = []
        excerpts = []
        for index, (domain, status_info) in enumerate(zip((item[0] for item in DOMAINS), statuses), start=1):
            status, quality, uncertain, uncertainty_note, applicable, applicability_note, scope = status_info
            observation_key = f"OBS-0001-{domain}"
            observations.append({
                "observation_key": observation_key,
                "assessment_key": "AIA-0001",
                "source_id": "SRC-0001",
                "domain_code": domain,
                "evidence_status": status,
                "evidence_quality": quality,
                "uncertainty_flag": uncertain,
                "uncertainty_note": uncertainty_note,
                "is_applicable": applicable,
                "applicability_note": applicability_note,
                "reviewed_scope": scope,
            })
            if status in {"documented", "absent", "unclear"}:
                excerpts.append({
                    "excerpt_key": f"EXT-{index:04d}",
                    "observation_key": observation_key,
                    "source_id": "SRC-0001",
                    "source_location": "page:1",
                    "evidence_excerpt": f"Evidence for {domain}.",
                })
        self.assertEqual(validate_observations(observations, excerpts), [])

    def test_not_disclosed_cannot_be_coded_as_absent(self) -> None:
        rows = [{
            "observation_key": f"OBS-0001-{domain}",
            "assessment_key": "AIA-0001",
            "source_id": "SRC-0001",
            "domain_code": domain,
            "evidence_status": "not_disclosed",
            "evidence_quality": "2",
            "uncertainty_flag": "false",
            "uncertainty_note": "",
            "is_applicable": "true",
            "applicability_note": "",
            "reviewed_scope": "pages 1-2 reviewed",
        } for domain in (item[0] for item in DOMAINS)]
        errors = validate_observations(rows, [])
        self.assertTrue(any("not_disclosed status requires quality 0" in error for error in errors))
