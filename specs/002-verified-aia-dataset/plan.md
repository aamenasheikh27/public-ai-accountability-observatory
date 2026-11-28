# Implementation Plan: Verified AIA Dataset

**Branch**: `002-verified-aia-dataset` | **Date**: 2026-11-28 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/002-verified-aia-dataset/spec.md`

## Summary

Create a reproducible research-data workflow around the existing 13 PDF and one DOCX source files. Keep those originals immutable, inventory every file under a stable `source_id`, separate unreviewed extraction staging from manually coded governance evidence, and publish only verified records in a deterministic MySQL-ready form. Load verified releases into Feature 001 through a deterministic transactional import. Feature 001's five core tables are a useful base, but do not currently preserve all required source identity, assessment metadata, multi-excerpt evidence, or observation uniqueness. Define a minimal additive schema extension; do not replace the Feature 001 model.

## Technical Context

**Language/Version**: Python 3.11+ for local deterministic metadata extraction and validation.

**Primary Dependencies**: `jsonschema` for contract validation, `pypdf` for optional PDF text extraction, and `python-docx` for optional DOCX text extraction; Python standard library for CSV/JSON, hashing, and orchestration; MySQL 8 client for database work. Extraction output is always unverified staging.

**Storage**: Immutable files in `data/raw/aia_reports/`; UTF-8 CSV/JSON staging and verified files under `data/staging/` and `data/verified/`; MySQL 8, initialized with Feature 001 plus a minimal additive Feature 002 migration.

**Testing**: Python `unittest` for deterministic inventory/extraction, contract validation, evidence rules, promotion, date-conflict resolution, deterministic import preparation, and idempotency; JSON Schema validation for all data contracts; and SQL integration checks for the additive migration and transactional verified-release import against a disposable MySQL 8 database. Promotion tests cover SC-006's second-researcher sampling threshold, distinct reviewer attribution, cited source/location, rationale, disagreement resolution, and reproducibility from the cited report and documented coding guide. The importer must reject staging and unverified records. Human review remains an explicit acceptance gate and is not automated by tests.

**Target Platform**: Local research workstation; Windows-compatible paths and commands, with portable file encodings and line endings.

**Project Type**: Offline research data workflow and SQL data contract; no web UI, API, scraping service, or dashboard.

**Performance Goals**: Inventory and validate the currently collected corpus of approximately 14 files in one local run; no throughput target is required because correctness and reproducibility take priority.

**Constraints**: Do not alter raw reports; every source has a unique, stable, non-null internal `source_id` independent of the nullable official identifier; do not scrape beyond the collected corpus, perform statistical analysis, build Power BI dashboards, use ML or LLM classification, automatically assign governance meaning/evidence quality/uncertainty/applicability, or make ethical/legal compliance judgments. Import only human-verified releases.

**Scale/Scope**: Initial corpus is 14 source files (13 PDF, one DOCX) as present at planning time. Final assessment/version count follows reviewed corpus disposition and deduplication, not file count.

## Constitution Check

| Principle / gate | Plan alignment |
|---|---|
| Transparency and auditability | Source manifest, stable identifiers, immutable originals, source-location/excerpt retention, and import logs preserve an audit trail. |
| Accountability at every level | Each substantive observation records human review attribution and verification status. |
| Evidence-based governance | Governance meaning and evidence-quality judgments are manual and tied to published text; non-disclosure is not interpreted as real-world absence. |
| Research review and methodological rigor | The researcher documents methodology, coding rules, and provenance; the feature's specified second-researcher sample review is recorded. Optional peer review may be sought when available but is not a general external approval gate. |
| Continuous evolution | Versioned source records and additive schema changes preserve history and allow later review. |
| Workflow / quality gates | Specification precedes implementation; reproducible validation and a no-unverified-import gate are mandatory. |

**Gate result**: PASS. No automated substantive coding or raw-source mutation is permitted. The schema extension is bounded to demonstrated data-contract gaps and preserves Feature 001 tables and existing analytical behavior; no existing aggregate queries are changed and no statistical analysis is performed. Researcher methodology/provenance self-review and the feature-specific SC-006 independent sample review are required; external community approval is not.

## Project Structure

### Documentation (this feature)

```text
specs/002-verified-aia-dataset/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── source-manifest.schema.json
│   ├── assessment-metadata.schema.json
│   ├── metadata-field-state.schema.json
│   ├── safeguard-observation.schema.json
│   ├── evidence-excerpt.schema.json
│   ├── mysql-records.schema.json
│   └── verified-dataset.schema.json
└── tasks.md                         # generated in /speckit-tasks
```

### Source Code (repository root)

```text
data/
├── raw/
│   └── aia_reports/                 # input originals; never edited by workflow
├── staging/
│   ├── source_manifest.csv
│   ├── departments.csv
│   ├── ai_systems.csv
│   ├── assessment_metadata.csv
│   ├── metadata_field_states.csv
│   ├── safeguard_observations.csv
│   ├── evidence_excerpts.csv
│   ├── independent_review.csv
│   └── extraction/                  # optional derived text, linked to source_id
└── verified/
    ├── source_manifest.csv
    ├── departments.csv
    ├── ai_systems.csv
    ├── assessments.csv
    ├── assessment_sources.csv
    ├── assessment_context.csv
    ├── metadata_field_states.csv
    ├── safeguard_domains.csv
    ├── safeguard_evidence.csv
    ├── evidence_excerpts.csv
    ├── mysql-records.json
    ├── mysql-preparation-report.json
    └── verification_manifest.json

src/aia_dataset/
├── inventory.py
├── extract_metadata.py              # objective metadata assistance only
├── validate_dataset.py              # staging/verified contract checks
├── promote_verified.py              # human-review gate and verified release creation
├── prepare_mysql.py                 # deterministic import preparation
├── import_mysql.py                  # verified-only transactional database load
├── contracts.py
├── domains.py
└── io.py

tests/
├── fixtures/                        # synthetic records; never copies of raw sources
├── test_inventory.py
├── test_extract_metadata.py
├── test_validate_dataset.py
├── test_contracts.py
├── test_evidence_validation.py
├── test_promotion.py
├── test_prepare_mysql.py
└── integration/
    └── test_mysql_import.py          # disposable MySQL 8 only

specs/002-verified-aia-dataset/sql/
└── migrations/
    └── 001_verified_aia_dataset.sql # additive columns/tables/constraints only
```

**Structure Decision**: This is a local, offline research workflow. Human-readable CSV files are the researcher-facing exchange format; JSON Schemas specify their row/object contracts and a deterministic manifest pins generated outputs and raw-file hashes. SQL remains the MySQL interface. There is no external API contract; the `contracts/` artifacts define file interfaces consumed by researchers and local validation/import tools.

## Constitution Check (Post-Design)

| Gate | Result | Design evidence |
|---|---|---|
| Source materials remain auditable and unchanged | PASS | Hash inventory of raw sources; all extraction outputs reside outside `data/raw/`. |
| Human responsibility for substantive coding | PASS | Separate metadata extraction and governance coding files; verification status required before promotion. |
| Evidence and uncertainty remain distinct | PASS | Status, nullable quality, uncertainty, and applicability are separate; unclear/unknown use NULL quality with uncertainty=true, not-applicable uses NULL quality and applicable=false, and such rows are excluded from quality statistics. |
| No misleading inference from missing disclosure | PASS | Explicit status definitions and reviewed-scope evidence for `not_disclosed`; no absence inference. |
| Scope remains bounded | PASS | No additional scraping, ML/LLM classification, statistical analysis, compliance judgments, or dashboard; local extraction is limited to objective metadata and import is verified-only. |
| Feature 001 compatibility | PASS WITH ADDITIVE MIGRATION | Research found concrete data-contract gaps; Feature 002's `001_verified_aia_dataset.sql` adds only what is needed, including nullable evidence quality for uncertain/not-applicable statuses, and includes pre-import validation. Existing tables and aggregate queries are retained unchanged. |

## Complexity Tracking

No constitution violations. The additive migration is justified by specific incompatibilities in the existing Feature 001 schema; alternatives and details are documented in [research.md](research.md).
