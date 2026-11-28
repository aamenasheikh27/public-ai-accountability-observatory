from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from aia_dataset.prepare_mysql import prepare_mysql
from aia_dataset.promote_verified import promote
from aia_dataset.validate_dataset import validate_staging
from support import build_verified_release


class EndToEndWorkflowTests(unittest.TestCase):
    def test_synthetic_source_can_be_validated_promoted_and_prepared(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            raw_dir = root / "raw"
            raw_dir.mkdir()
            raw_bytes = b"synthetic immutable source"
            (raw_dir / "synthetic.pdf").write_bytes(raw_bytes)
            staging_dir = build_verified_release(root / "staging")
            (staging_dir / "verification_manifest.json").unlink()
            (staging_dir / "validation_report.json").unlink()

            self.assertEqual(validate_staging(staging_dir, raw_dir, require_verified=True), [])
            release_dir = promote(staging_dir, raw_dir, root / "verified")
            prepared, report = prepare_mysql(release_dir)
            self.assertTrue(prepared.is_file())
            self.assertTrue(report.is_file())
            self.assertEqual(validate_staging(release_dir, raw_dir, require_verified=True), [])
