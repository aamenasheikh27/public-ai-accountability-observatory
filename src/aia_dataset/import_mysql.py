"""Verified-only transactional MySQL loader for frozen releases."""

from __future__ import annotations

import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .domains import DOMAINS
from .io import read_json, sha256_file, write_json
from .prepare_mysql import build_mysql_records


class ImportError(ValueError):
    """Raised when a release cannot be safely loaded into Feature 001."""


def _nullable(value: Any) -> Any:
    return None if value == "" else value


def _execute(cursor: Any, statement: str, values: tuple[Any, ...] = ()) -> None:
    cursor.execute(statement, values)


def _fetch_id(cursor: Any, statement: str, values: tuple[Any, ...], label: str) -> int:
    _execute(cursor, statement, values)
    row = cursor.fetchone()
    if not row:
        raise ImportError(f"Unable to resolve database ID for {label}.")
    return int(row[0])


def _insert_departments(cursor: Any, rows: list[dict[str, Any]]) -> dict[str, int]:
    mapping: dict[str, int] = {}
    for row in rows:
        _execute(
            cursor,
            """INSERT INTO departments
               (department_key, department_name, department_short_name, department_url)
               VALUES (%s, %s, %s, %s)
               ON DUPLICATE KEY UPDATE department_key=VALUES(department_key), department_name=VALUES(department_name),
                 department_short_name=VALUES(department_short_name), department_url=VALUES(department_url)""",
            (row["department_key"], row["department_name"], row["department_short_name"], row["department_url"]),
        )
        mapping[row["department_key"]] = _fetch_id(
            cursor,
            "SELECT department_id FROM departments WHERE department_key=%s",
            (row["department_key"],),
            f"department {row['department_key']}",
        )
    return mapping


def _insert_systems(cursor: Any, rows: list[dict[str, Any]], department_ids: dict[str, int]) -> dict[str, int]:
    mapping: dict[str, int] = {}
    for row in rows:
        department_id = department_ids[row["department_key"]]
        _execute(
            cursor,
            """INSERT INTO ai_systems
               (system_key, department_id, system_name, system_description, system_type, is_ai_supported)
               VALUES (%s, %s, %s, %s, %s, %s)
               ON DUPLICATE KEY UPDATE system_key=VALUES(system_key), department_id=VALUES(department_id),
                 system_name=VALUES(system_name), system_description=VALUES(system_description),
                 system_type=VALUES(system_type), is_ai_supported=VALUES(is_ai_supported)""",
            (row["system_key"], department_id, row["system_name"], row["system_description"], row["system_type"], row["is_ai_supported"]),
        )
        mapping[row["system_key"]] = _fetch_id(
            cursor,
            "SELECT system_id FROM ai_systems WHERE system_key=%s",
            (row["system_key"],),
            f"system {row['system_key']}",
        )
    return mapping


def _insert_sources(cursor: Any, rows: list[dict[str, Any]]) -> None:
    for row in rows:
        if row.get("duplicate_of_source_id"):
            continue
        _insert_source(cursor, row)
    for row in rows:
        if not row.get("duplicate_of_source_id"):
            continue
        cursor.execute(
            "SELECT source_id FROM aia_source_files WHERE source_id=%s",
            (row["duplicate_of_source_id"],),
        )
        if not cursor.fetchone():
            raise ImportError(
                f"Duplicate source {row['source_id']} references unknown source {row['duplicate_of_source_id']}."
            )
        _insert_source(cursor, row)


def _insert_source(cursor: Any, row: dict[str, Any]) -> None:
    cursor.execute("SELECT source_id, raw_sha256 FROM aia_source_files WHERE filename=%s", (row["filename"],))
    existing = cursor.fetchone()
    if existing and (existing[0] != row["source_id"] or existing[1] != row["raw_sha256"]):
        raise ImportError(f"Existing source filename conflicts with release provenance: {row['filename']}")
    _execute(
        cursor,
        """INSERT INTO aia_source_files
               (source_id, official_source_id, official_source_id_unavailable_reason, filename,
                file_format, official_url, official_url_unavailable_reason, department_name,
                assessment_title, raw_sha256, publication_date, update_date, version_label,
                disposition, disposition_reason, duplicate_of_source_id, assessment_key, notes)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
               ON DUPLICATE KEY UPDATE official_source_id=VALUES(official_source_id),
                 official_source_id_unavailable_reason=VALUES(official_source_id_unavailable_reason),
                 file_format=VALUES(file_format), official_url=VALUES(official_url),
                 official_url_unavailable_reason=VALUES(official_url_unavailable_reason),
                 department_name=VALUES(department_name), assessment_title=VALUES(assessment_title),
                 raw_sha256=VALUES(raw_sha256), publication_date=VALUES(publication_date),
                 update_date=VALUES(update_date), version_label=VALUES(version_label),
                 disposition=VALUES(disposition), disposition_reason=VALUES(disposition_reason),
                 duplicate_of_source_id=VALUES(duplicate_of_source_id),
                 assessment_key=VALUES(assessment_key), notes=VALUES(notes)""",
        tuple(_nullable(row.get(key)) for key in (
            "source_id", "official_source_id", "official_source_id_unavailable_reason",
            "filename", "file_format", "official_url", "official_url_unavailable_reason",
            "department_name", "assessment_title", "raw_sha256", "publication_date",
            "update_date", "version_label", "disposition", "disposition_reason",
            "duplicate_of_source_id", "assessment_key", "notes",
        )),
    )


def _insert_assessments(
    cursor: Any,
    rows: list[dict[str, Any]],
    system_ids: dict[str, int],
    department_ids: dict[str, int],
) -> dict[str, int]:
    mapping: dict[str, int] = {}
    for row in rows:
        _execute(
            cursor,
            """INSERT INTO assessments
               (assessment_key, system_id, department_id, assessment_title, assessment_url,
                publication_date, update_date, version_number, version_label, version_date,
                is_current_version, supersedes_assessment_id, impact_level, assessment_score)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, NULL, %s, %s)
               ON DUPLICATE KEY UPDATE system_id=VALUES(system_id),
                 department_id=VALUES(department_id), assessment_title=VALUES(assessment_title),
                 assessment_url=VALUES(assessment_url), publication_date=VALUES(publication_date),
                 update_date=VALUES(update_date), version_number=VALUES(version_number),
                 version_label=VALUES(version_label), version_date=VALUES(version_date),
                 is_current_version=VALUES(is_current_version), impact_level=VALUES(impact_level),
                 assessment_score=VALUES(assessment_score)""",
            (
                row["assessment_key"], system_ids[row["system_key"]], department_ids[row["department_key"]],
                row["assessment_title"], row["assessment_url"], row["publication_date"],
                row["update_date"], row["version_number"], row["version_label"], row["version_date"],
                row["is_current_version"], row["impact_level"], row["assessment_score"],
            ),
        )
        mapping[row["assessment_key"]] = _fetch_id(
            cursor,
            "SELECT assessment_id FROM assessments WHERE assessment_key=%s",
            (row["assessment_key"],),
            f"assessment {row['assessment_key']}",
        )
    for row in rows:
        predecessor_key = row.get("supersedes_assessment_key")
        if predecessor_key:
            if predecessor_key not in mapping:
                raise ImportError(f"Assessment version references an unimported predecessor: {predecessor_key}")
            _execute(
                cursor,
                "UPDATE assessments SET supersedes_assessment_id=%s WHERE assessment_key=%s",
                (mapping[predecessor_key], row["assessment_key"]),
            )
    return mapping


def _insert_domains(cursor: Any, rows: list[dict[str, Any]]) -> dict[str, int]:
    mapping: dict[str, int] = {}
    for row in rows:
        _execute(
            cursor,
            """INSERT INTO safeguard_domains (domain_code, domain_name, domain_definition, sort_order)
               VALUES (%s, %s, %s, %s)
               ON DUPLICATE KEY UPDATE domain_name=VALUES(domain_name),
                 domain_definition=VALUES(domain_definition), sort_order=VALUES(sort_order)""",
            (row["domain_code"], row["domain_name"], row["domain_definition"], row["sort_order"]),
        )
        mapping[row["domain_code"]] = _fetch_id(
            cursor,
            "SELECT domain_id FROM safeguard_domains WHERE domain_code=%s",
            (row["domain_code"],),
            f"domain {row['domain_code']}",
        )
    return mapping


def load_transaction(
    connection: Any,
    records: dict[str, Any],
    *,
    release_id: str,
    release_hash: str,
    imported_by: str,
) -> dict[str, list[int]]:
    """Apply one complete import; callers own the connection lifecycle."""
    cursor = connection.cursor()
    affected: dict[str, list[int]] = {
        "department_ids": [], "system_ids": [], "assessment_ids": [], "evidence_ids": [],
    }
    try:
        connection.start_transaction()
        cursor.execute("SHOW TABLES LIKE 'aia_import_releases'")
        if not cursor.fetchone():
            raise ImportError("Feature 002 migration is not applied (aia_import_releases table is missing).")
        cursor.execute("SELECT release_sha256 FROM aia_import_releases WHERE release_id=%s", (release_id,))
        existing_release = cursor.fetchone()
        if existing_release and existing_release[0] != release_hash:
            raise ImportError(f"Release ID {release_id} already exists with a different hash.")

        department_ids = _insert_departments(cursor, records["departments"])
        system_ids = _insert_systems(cursor, records["ai_systems"], department_ids)
        _insert_sources(cursor, records["source_files"])
        assessment_ids = _insert_assessments(cursor, records["assessments"], system_ids, department_ids)
        domain_ids = _insert_domains(cursor, records["safeguard_domains"])

        for row in records["assessment_sources"]:
            _execute(
                cursor,
                """INSERT INTO aia_assessment_sources (assessment_id, source_id, is_primary_source)
                   VALUES (%s, %s, %s) ON DUPLICATE KEY UPDATE is_primary_source=VALUES(is_primary_source)""",
                (assessment_ids[row["assessment_key"]], row["source_id"], row["is_primary_source"]),
            )
        for row in records["assessment_context"]:
            _execute(
                cursor,
                """INSERT INTO aia_assessment_context
                   (assessment_id, system_purpose, decision_context, affected_population, personal_data_use,
                    human_involvement, human_override_information)
                   VALUES (%s, %s, %s, %s, %s, %s, %s)
                   ON DUPLICATE KEY UPDATE system_purpose=VALUES(system_purpose),
                     decision_context=VALUES(decision_context), affected_population=VALUES(affected_population),
                     personal_data_use=VALUES(personal_data_use), human_involvement=VALUES(human_involvement),
                     human_override_information=VALUES(human_override_information)""",
                (assessment_ids[row["assessment_key"]], row["system_purpose"], row["decision_context"],
                 row["affected_population"], row["personal_data_use"], row["human_involvement"],
                 row["human_override_information"]),
            )
        for row in records["metadata_field_states"]:
            claim = {
                key: row.get(key)
                for key in ("assessment_key", "source_id", "field_name", "information_status", "claimed_value", "source_location", "source_excerpt", "notes")
            }
            claim_hash = hashlib.sha256(json.dumps(claim, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()
            _execute(
                cursor,
                """INSERT INTO aia_metadata_field_states
                   (assessment_id, source_id, field_name, information_status, claimed_value,
                    source_location, source_excerpt, notes, claim_hash)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                   ON DUPLICATE KEY UPDATE claimed_value=VALUES(claimed_value),
                     source_location=VALUES(source_location), source_excerpt=VALUES(source_excerpt),
                     notes=VALUES(notes)""",
                (assessment_ids[row["assessment_key"]], row["source_id"], row["field_name"],
                 row["information_status"], row.get("claimed_value"), row.get("source_location"),
                 row.get("source_excerpt"), row.get("notes"), claim_hash),
            )

        evidence_ids: dict[str, int] = {}
        for row in records["safeguard_evidence"]:
            _execute(
                cursor,
                """INSERT INTO safeguard_evidence
                   (assessment_id, domain_id, evidence_status, evidence_quality, uncertainty_flag,
                    uncertainty_note, is_applicable, applicability_note, evidence_excerpt, source_url,
                    source_page_or_section, researcher_notes, reviewed_by, reviewed_at, verification_status)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                   ON DUPLICATE KEY UPDATE evidence_status=VALUES(evidence_status),
                     evidence_quality=VALUES(evidence_quality), uncertainty_flag=VALUES(uncertainty_flag),
                     uncertainty_note=VALUES(uncertainty_note), is_applicable=VALUES(is_applicable),
                     applicability_note=VALUES(applicability_note), evidence_excerpt=VALUES(evidence_excerpt),
                     source_url=VALUES(source_url), source_page_or_section=VALUES(source_page_or_section),
                     researcher_notes=VALUES(researcher_notes), reviewed_by=VALUES(reviewed_by),
                     reviewed_at=VALUES(reviewed_at), verification_status=VALUES(verification_status)""",
                (assessment_ids[row["assessment_key"]], domain_ids[row["domain_code"]], row["evidence_status"],
                 row["evidence_quality"], row["uncertainty_flag"], row["uncertainty_note"],
                 row["is_applicable"], row["applicability_note"], row["evidence_excerpt"],
                 row["source_url"], row["source_page_or_section"], row["researcher_notes"],
                 row["reviewed_by"], _mysql_datetime(row["reviewed_at"]), row["verification_status"]),
            )
            evidence_ids[row["observation_key"]] = _fetch_id(
                cursor,
                "SELECT evidence_id FROM safeguard_evidence WHERE assessment_id=%s AND domain_id=%s",
                (assessment_ids[row["assessment_key"]], domain_ids[row["domain_code"]]),
                f"evidence {row['observation_key']}",
            )
        for row in records["evidence_excerpts"]:
            _execute(
                cursor,
                """INSERT INTO aia_evidence_excerpts
                   (excerpt_key, evidence_id, source_id, source_url, source_location, evidence_excerpt, excerpt_context)
                   VALUES (%s, %s, %s, %s, %s, %s, %s)
                   ON DUPLICATE KEY UPDATE evidence_id=VALUES(evidence_id), source_id=VALUES(source_id),
                     source_url=VALUES(source_url), source_location=VALUES(source_location),
                     evidence_excerpt=VALUES(evidence_excerpt), excerpt_context=VALUES(excerpt_context)""",
                (row["excerpt_key"], evidence_ids[row["observation_key"]], row["source_id"],
                 row["source_url"], row["source_location"], row["evidence_excerpt"], row["excerpt_context"]),
            )

        affected = {
            "department_ids": sorted(department_ids.values()),
            "system_ids": sorted(system_ids.values()),
            "assessment_ids": sorted(assessment_ids.values()),
            "evidence_ids": sorted(evidence_ids.values()),
        }
        cursor.execute(
            """INSERT INTO aia_import_releases (release_id, release_sha256, imported_by, affected_ids_json)
               VALUES (%s, %s, %s, %s)
               ON DUPLICATE KEY UPDATE release_sha256=VALUES(release_sha256),
                 imported_by=VALUES(imported_by), affected_ids_json=VALUES(affected_ids_json)""",
            (release_id, release_hash, imported_by, json.dumps(affected, sort_keys=True)),
        )
        assessment_keys = [row["assessment_key"] for row in records["assessments"]]
        placeholders = ", ".join(["%s"] * len(assessment_keys))
        cursor.execute(
            f"""SELECT COUNT(*) FROM safeguard_evidence se
                JOIN assessments a ON a.assessment_id=se.assessment_id
                WHERE a.assessment_key IN ({placeholders})""",
            tuple(assessment_keys),
        )
        observed_count = int(cursor.fetchone()[0])
        expected_count = len(records["safeguard_evidence"])
        if observed_count != expected_count:
            raise ImportError(
                f"Evidence row count mismatch before commit: expected {expected_count}, got {observed_count}."
            )
        connection.commit()
        return affected
    except Exception:
        connection.rollback()
        raise
    finally:
        cursor.close()


def import_release(release_dir: Path, *, expected_release_id: str, imported_by: str) -> dict[str, list[int]]:
    if not expected_release_id.startswith("REL-") or "/" in expected_release_id or "\\" in expected_release_id or ".." in expected_release_id:
        raise ImportError("Release ID has an invalid format.")
    manifest_path = release_dir / "verification_manifest.json"
    manifest = read_json(manifest_path)
    if manifest.get("release_id") != expected_release_id:
        raise ImportError("Requested release ID does not match the verified release directory.")
    if manifest.get("verified") is not True or manifest.get("validation", {}).get("passed") is not True:
        raise ImportError("Unverified or failed releases cannot be imported.")
    records = build_mysql_records(release_dir)
    records_path = release_dir / "mysql-records.json"
    if not records_path.is_file():
        raise ImportError("Run prepare-mysql successfully before importing this release.")
    report_path = release_dir / "mysql-preparation-report.json"
    report = read_json(report_path)
    if report.get("records_sha256") != sha256_file(records_path):
        raise ImportError("Prepared MySQL records changed after validation.")
    if read_json(records_path) != records:
        raise ImportError("Prepared records no longer match the verified release inputs.")
    release_hash = sha256_file(manifest_path)
    config = {
        "host": os.environ.get("MYSQL_HOST"),
        "port": int(os.environ.get("MYSQL_PORT", "3306")),
        "user": os.environ.get("MYSQL_USER"),
        "password": os.environ.get("MYSQL_PASSWORD"),
        "database": os.environ.get("MYSQL_DATABASE"),
        "autocommit": False,
    }
    missing = [key for key, value in config.items() if key != "port" and not value]
    if missing:
        raise ImportError(f"Database connection settings are missing: {', '.join(missing)}")
    import mysql.connector

    connection = mysql.connector.connect(**config)
    try:
        try:
            affected = load_transaction(
                connection,
                records,
                release_id=expected_release_id,
                release_hash=release_hash,
                imported_by=imported_by,
            )
        except Exception as error:
            _write_import_log(
                release_dir,
                expected_release_id,
                release_hash,
                status="rolled_back",
                imported_by=imported_by,
                error=str(error),
            )
            raise ImportError(f"MySQL import failed and the release transaction was rolled back: {error}") from error
        _write_import_log(
            release_dir,
            expected_release_id,
            release_hash,
            status="committed",
            imported_by=imported_by,
            affected_ids=affected,
        )
        return affected
    finally:
        connection.close()


def _mysql_datetime(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is not None:
        return parsed.astimezone(timezone.utc).replace(tzinfo=None)
    return parsed


def _write_import_log(
    release_dir: Path,
    release_id: str,
    release_hash: str,
    *,
    status: str,
    imported_by: str,
    affected_ids: dict[str, list[int]] | None = None,
    error: str | None = None,
) -> Path:
    attempted_at = datetime.now(timezone.utc)
    log_dir = release_dir.parent.parent / "import-logs" / release_id
    log_path = log_dir / f"{attempted_at.strftime('%Y%m%dT%H%M%S%fZ')}-{status}.json"
    write_json(log_path, {
        "release_id": release_id,
        "release_sha256": release_hash,
        "attempted_at": attempted_at.isoformat(),
        "status": status,
        "imported_by": imported_by,
        "affected_ids": affected_ids or {},
        "error": error,
    })
    return log_path
