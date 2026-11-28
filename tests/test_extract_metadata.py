from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from aia_dataset.extract_metadata import extract_candidates
from aia_dataset.inventory import inventory_sources
from aia_dataset.io import read_csv


class ExtractMetadataTests(unittest.TestCase):
    def test_json_literal_candidates_are_source_linked_and_pending(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            raw = root / "raw"
            staging = root / "staging"
            raw.mkdir()
            staging.mkdir()
            (raw / "source.json").write_text(
                '{"System Name":"Literal System","Impact Level":"2","Human Oversight":"meaning"}',
                encoding="utf-8",
            )
            manifest = staging / "source_manifest.csv"
            inventory_sources(raw, manifest)

            rows = extract_candidates(manifest, raw, staging)
            self.assertEqual(len(rows), 2)
            self.assertEqual({row["field_name"] for row in rows}, {"system_name", "impact_level"})
            self.assertTrue(all(row["source_id"] == "SRC-0001" for row in rows))
            self.assertTrue(all(row["verification_status"] == "pending" for row in rows))
            self.assertNotIn("evidence_quality", rows[0])
            self.assertNotIn("evidence_status", rows[0])
            self.assertTrue((staging / "extraction" / "SRC-0001.txt").is_file())
            self.assertEqual(len(read_csv(staging / "metadata_candidates.csv")), 2)

    def test_unrecognized_format_is_preserved_for_manual_review(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            raw = root / "raw"
            staging = root / "staging"
            raw.mkdir()
            staging.mkdir()
            (raw / "source.bin").write_bytes(b"binary")
            manifest = staging / "source_manifest.csv"
            inventory_sources(raw, manifest)

            rows = extract_candidates(manifest, raw, staging)
            self.assertEqual(rows, [])
            self.assertFalse((staging / "extraction" / "SRC-0001.txt").exists())
