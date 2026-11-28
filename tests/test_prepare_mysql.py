from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from aia_dataset.prepare_mysql import build_mysql_records, prepare_mysql
from support import build_verified_release


class PrepareMysqlTests(unittest.TestCase):
    def test_only_frozen_verified_release_can_be_prepared(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            release = build_verified_release(Path(temp))
            records = build_mysql_records(release)
            self.assertEqual(len(records["assessments"]), 1)
            self.assertEqual(len(records["safeguard_evidence"]), 8)
            self.assertIsNone(next(
                row["evidence_quality"] for row in records["safeguard_evidence"]
                if row["evidence_status"] == "unknown"
            ))
            first, report = prepare_mysql(release)
            first_bytes = first.read_bytes()
            first_hash = report.read_bytes()
            second, second_report = prepare_mysql(release)
            self.assertEqual(first_bytes, second.read_bytes())
            self.assertEqual(first_hash, second_report.read_bytes())

    def test_missing_verified_manifest_blocks_staging_import(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaisesRegex(ValueError, "manifest is missing"):
                build_mysql_records(Path(temp))
