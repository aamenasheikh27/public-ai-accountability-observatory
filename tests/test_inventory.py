from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from aia_dataset.inventory import inventory_sources, validate_manifest


class InventoryTests(unittest.TestCase):
    def test_initial_ids_are_deterministic_and_reinventory_preserves_ids(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            raw = root / "raw"
            raw.mkdir()
            (raw / "b.pdf").write_bytes(b"b")
            (raw / "a.docx").write_bytes(b"a")
            manifest = root / "manifest.csv"

            first = inventory_sources(raw, manifest)
            self.assertEqual([(row["filename"], row["source_id"]) for row in first], [
                ("a.docx", "SRC-0001"), ("b.pdf", "SRC-0002"),
            ])
            (raw / "c.json").write_text("{}", encoding="utf-8")
            second = inventory_sources(raw, manifest)
            ids = {row["filename"]: row["source_id"] for row in second}
            self.assertEqual(ids, {"a.docx": "SRC-0001", "b.pdf": "SRC-0002", "c.json": "SRC-0003"})
            self.assertEqual(validate_manifest(raw, manifest), [])

    def test_changed_raw_file_does_not_replace_recorded_hash(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            raw = root / "raw"
            raw.mkdir()
            source = raw / "report.pdf"
            source.write_bytes(b"original")
            manifest = root / "manifest.csv"
            inventory_sources(raw, manifest)
            source.write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "Raw source changed"):
                inventory_sources(raw, manifest)
            self.assertTrue(validate_manifest(raw, manifest))

    def test_missing_manifest_source_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            raw = root / "raw"
            raw.mkdir()
            (raw / "one.json").write_text("{}", encoding="utf-8")
            manifest = root / "manifest.csv"
            inventory_sources(raw, manifest)
            (raw / "two.json").write_text("{}", encoding="utf-8")
            self.assertTrue(any("missing from manifest" in error for error in validate_manifest(raw, manifest)))
