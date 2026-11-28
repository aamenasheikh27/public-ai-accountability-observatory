from __future__ import annotations

import unittest
from pathlib import Path

from aia_dataset.contracts import validate_records


class ContractTests(unittest.TestCase):
    def test_all_contracts_are_valid_json_schemas(self) -> None:
        contracts = Path("specs/002-verified-aia-dataset/contracts")
        for path in contracts.glob("*.schema.json"):
            with self.subTest(schema=path.name):
                errors = validate_records([], path.name, contracts_dir=contracts)
                self.assertEqual(errors, [])

    def test_source_manifest_requires_project_id_and_valid_provenance(self) -> None:
        base = {
            "source_id": "SRC-0001",
            "official_source_id": None,
            "official_source_id_unavailable_reason": "No government identifier found.",
            "filename": "aia.pdf",
            "department_name": None,
            "assessment_title": None,
            "official_url": None,
            "official_url_unavailable_reason": "No official URL verified yet.",
            "file_format": "pdf",
            "publication_date": None,
            "update_date": None,
            "version_label": None,
            "raw_sha256": "a" * 64,
            "disposition": "pending_review",
            "disposition_reason": None,
            "duplicate_of_source_id": None,
            "assessment_key": None,
            "notes": None,
        }
        self.assertEqual(validate_records([base], "source-manifest.schema.json"), [])
        invalid = dict(base, source_id=None)
        self.assertTrue(validate_records([invalid], "source-manifest.schema.json"))

    def test_mysql_projection_resolves_local_contract_references(self) -> None:
        errors = validate_records([{}], "mysql-records.schema.json")
        self.assertTrue(errors)
        self.assertFalse(any("Unresolvable" in error for error in errors))
