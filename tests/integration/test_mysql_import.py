from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path

from aia_dataset.import_mysql import import_release, load_transaction
from aia_dataset.prepare_mysql import prepare_mysql
from support import build_verified_release

MYSQL_CONFIGURED = all(
    os.environ.get(name)
    for name in ("MYSQL_TEST_DATABASE", "MYSQL_TEST_USER", "MYSQL_TEST_PASSWORD")
)


class MysqlImportIntegrationTests(unittest.TestCase):
    @unittest.skipUnless(MYSQL_CONFIGURED, "Set MYSQL_TEST_* variables for a disposable MySQL 8 database.")
    def test_disposable_mysql_migration_and_transaction_rollback(self) -> None:
        database = os.environ["MYSQL_TEST_DATABASE"]
        if "test" not in database.lower():
            self.fail("Refusing to run integration setup unless MYSQL_TEST_DATABASE is clearly a test database.")
        import mysql.connector

        config = {
            "host": os.environ.get("MYSQL_TEST_HOST", "127.0.0.1"),
            "port": int(os.environ.get("MYSQL_TEST_PORT", "3306")),
            "user": os.environ["MYSQL_TEST_USER"],
            "password": os.environ["MYSQL_TEST_PASSWORD"],
            "database": database,
            "autocommit": False,
        }
        connection = mysql.connector.connect(**config)
        cursor = connection.cursor()
        try:
            cursor.execute("SHOW TABLES")
            if cursor.fetchall():
                self.fail("The configured disposable test database must be empty before migration setup.")
            root = Path(__file__).resolve().parents[2]
            for relative in (
                "specs/001-accountability-data-foundation/sql/schema/001_create_core_tables.sql",
                "specs/001-accountability-data-foundation/sql/schema/002_reference_data.sql",
                "specs/002-verified-aia-dataset/sql/migrations/001_verified_aia_dataset.sql",
            ):
                script = (root / relative).read_text(encoding="utf-8")
                for statement in script.split(";"):
                    statement = statement.strip()
                    if statement:
                        cursor.execute(statement)
            connection.commit()
        finally:
            cursor.close()
            connection.close()

        original_env = {key: os.environ.get(key) for key in ("MYSQL_HOST", "MYSQL_PORT", "MYSQL_USER", "MYSQL_PASSWORD", "MYSQL_DATABASE")}
        os.environ.update({
            "MYSQL_HOST": config["host"],
            "MYSQL_PORT": str(config["port"]),
            "MYSQL_USER": config["user"],
            "MYSQL_PASSWORD": config["password"],
            "MYSQL_DATABASE": database,
        })
        try:
            with tempfile.TemporaryDirectory() as temp:
                release = build_verified_release(Path(temp))
                prepare_mysql(release)
                affected = import_release(
                    release,
                    expected_release_id=release.name,
                    imported_by="integration-test",
                )
                repeated = import_release(
                    release,
                    expected_release_id=release.name,
                    imported_by="integration-test",
                )
                self.assertEqual(affected, repeated)
                verify = mysql.connector.connect(**config)
                verify_cursor = verify.cursor()
                try:
                    verify_cursor.execute("SELECT COUNT(*) FROM safeguard_evidence")
                    self.assertEqual(verify_cursor.fetchone()[0], 8)
                    verify_cursor.execute("SELECT evidence_quality FROM safeguard_evidence WHERE evidence_status='unknown'")
                    self.assertIsNone(verify_cursor.fetchone()[0])
                    verify_cursor.execute("SELECT COUNT(*) FROM aia_import_releases")
                    self.assertEqual(verify_cursor.fetchone()[0], 1)
                    verify_cursor.execute("SELECT COUNT(*) FROM aia_evidence_excerpts")
                    self.assertEqual(verify_cursor.fetchone()[0], 4)
                finally:
                    verify_cursor.close()
                    verify.close()

                rollback_connection = mysql.connector.connect(**config)
                rollback_records = {
                    "departments": [{
                        "department_key": "DEP-ROLLBACK",
                        "department_name": "Rollback department",
                        "department_short_name": None,
                        "department_url": None,
                    }],
                    "ai_systems": [],
                    "source_files": [{
                        "source_id": "SRC-9000",
                        "official_source_id": None,
                        "official_source_id_unavailable_reason": "Test",
                        "filename": "rollback.pdf",
                        "file_format": "pdf",
                        "official_url": None,
                        "official_url_unavailable_reason": "Test",
                        "department_name": None,
                        "assessment_title": None,
                        "raw_sha256": "a" * 64,
                        "publication_date": None,
                        "update_date": None,
                        "version_label": None,
                        "disposition": "invalid",
                        "disposition_reason": "Forced test failure",
                        "duplicate_of_source_id": None,
                        "assessment_key": None,
                        "notes": None,
                    }],
                    "assessments": [],
                    "safeguard_domains": [],
                    "assessment_sources": [],
                    "assessment_context": [],
                    "metadata_field_states": [],
                    "safeguard_evidence": [],
                    "evidence_excerpts": [],
                }
                with self.assertRaises(Exception):
                    load_transaction(
                        rollback_connection,
                        rollback_records,
                        release_id="REL-20261129-rollback",
                        release_hash="b" * 64,
                        imported_by="integration-test",
                    )
                rollback_cursor = rollback_connection.cursor()
                try:
                    rollback_cursor.execute("SELECT COUNT(*) FROM departments WHERE department_key='DEP-ROLLBACK'")
                    self.assertEqual(rollback_cursor.fetchone()[0], 0)
                finally:
                    rollback_cursor.close()
                    rollback_connection.close()
        finally:
            for key, value in original_env.items():
                if value is None:
                    os.environ.pop(key, None)
                else:
                    os.environ[key] = value
