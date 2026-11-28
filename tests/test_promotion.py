from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from aia_dataset.domains import DOMAINS
from aia_dataset.promote_verified import promote, validate_independent_review


def _sample_rows() -> tuple[list[dict[str, str]], list[dict[str, str]]]:
    observations = []
    reviews = []
    for domain, *_ in DOMAINS:
        key = f"OBS-0001-{domain}"
        observations.append({
            "observation_key": key,
            "assessment_key": "AIA-0001",
            "source_id": "SRC-0001",
            "domain_code": domain,
            "evidence_status": "documented",
            "evidence_quality": "2",
            "is_applicable": "true",
            "reviewed_by": "researcher-a",
        })
        reviews.append({
            "assessment_key": "AIA-0001",
            "observation_key": key,
            "domain_code": domain,
            "source_id": "SRC-0001",
            "source_location": "page:1",
            "coding_guide_version": "0.1.0",
            "reproducibility_outcome": "reproduced",
            "rationale": "Independent review matched the cited passage.",
            "reviewer": "researcher-b",
            "independent_status": "documented",
            "independent_quality": "2",
            "independent_is_applicable": "true",
            "disagreement": "",
            "disagreement_resolution": "",
            "reviewed_at": "2026-11-29T00:00:00Z",
        })
    return observations, reviews


class PromotionTests(unittest.TestCase):
    def test_sc006_requires_domain_sample_and_independent_reviewer(self) -> None:
        observations, reviews = _sample_rows()
        self.assertEqual(validate_independent_review(observations, reviews), [])
        self.assertTrue(validate_independent_review(observations, reviews[:-1]))
        same_reviewer = [dict(row, reviewer="researcher-a") for row in reviews]
        self.assertTrue(any("distinct" in error for error in validate_independent_review(observations, same_reviewer)))

    def test_promotion_fails_closed_when_staging_is_incomplete(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            staging = root / "staging"
            raw = root / "raw"
            verified = root / "verified"
            staging.mkdir()
            raw.mkdir()
            with self.assertRaisesRegex(ValueError, "Verified promotion blocked"):
                promote(staging, raw, verified)
            self.assertFalse((verified / "releases").exists())
