# Quickstart: Verified AIA Dataset Workflow

## Purpose

This guide defines the local end-to-end researcher and importer validation path for Feature 002. It does not collect additional sources, classify governance evidence automatically, or run against a production database during development.

## Prerequisites

- Python 3.11 or newer, with the exact implementation version pinned in project configuration.
- Install the local package and pinned dependencies with `python -m pip install -e .`.
- MySQL 8 development database loaded from Feature 001 schema/reference data and the Feature 002 additive migration.
- Read-only access to `data/raw/aia_reports/`.
- Researcher/reviewer access to the official publications represented by the source files.
- Never store database credentials in the repository or release files.

## Expected Workflow

### 1. Inventory source files without modifying them

```powershell
python -m aia_dataset inventory --raw-dir data/raw/aia_reports --manifest data/staging/source_manifest.csv
```

Expected result: one manifest row per physical source file, unique non-null project `source_id`, original filename/format, SHA-256, blank/unknown metadata recorded as pending manual review, nullable separate `official_source_id`, and `pending_review` disposition. Initial IDs are assigned in filename order; later runs preserve existing assignments and append IDs for new files. A previously recorded hash is never silently replaced. Every staging, verified, evidence, and import row retains the internal `source_id`.

### 2. Review corpus disposition and assessment identities

```powershell
python -m aia_dataset validate-manifest --manifest data/staging/source_manifest.csv
```

Manually review the manifest before validation/promotion. Classify every file with a rationale, link duplicate downloads, distinguish summaries/supplements from official assessment versions, and assign assessment/system/department keys from source-supported information. If no date can be verified, keep it NULL with a reason; conflicting verifiable claims for the same date field use the most recent date while preserving all claims and source locations.

### 3. Extract objective metadata to staging

```powershell
python -m aia_dataset extract-metadata --manifest data/staging/source_manifest.csv --staging-dir data/staging
```

Expected result: optional derived text and literal metadata candidates are written to `data/staging/extraction/` and `metadata_candidates.csv`, linked to source ID/hash/locator and marked `pending`. No governance status, evidence quality, uncertainty, applicability, or substantive interpretation is assigned by extraction. Other formats remain for manual review.

### 4. Manually code and verify governance observations

Researchers manually complete `data/staging/assessments.csv`, `departments.csv`, `ai_systems.csv`, `metadata_field_states.csv`, `safeguard_observations.csv`, and `evidence_excerpts.csv` using the contracts and rubric in [data-model.md](data-model.md) and [coding-guide.md](../../docs/aia-dataset/coding-guide.md). Verify all eight domains per included assessment/version against the original report. Record exact quoted text and location for supporting evidence; for `not_disclosed`, record the reviewed report scope rather than a fabricated quote.

Expected result: all required metadata has been reviewed and each domain observation is human-coded with independent status, quality, uncertainty, applicability, reviewer attribution, and verification state. Complete `data/staging/independent_review.csv` and `data/staging/self_review.json` as documented in [independent-review.md](../../docs/aia-dataset/independent-review.md) and [verification-workflow.md](../../docs/aia-dataset/verification-workflow.md).

### 5. Validate staging and promote a verified release

```powershell
python -m aia_dataset validate --staging-dir data/staging --raw-dir data/raw/aia_reports
python -m aia_dataset promote --staging-dir data/staging --raw-dir data/raw/aia_reports --verified-dir data/verified
python -m aia_dataset validate --verified-dir data/verified/releases/<release_id> --raw-dir data/raw/aia_reports --require-verified
```

Expected result: staging validation reports schema, provenance, cardinality, duplicate, status/quality, non-applicability, date/version, and raw-hash errors. A passing staging validation only means current staging rows meet structural rules; it does not certify dataset completeness or import eligibility. Promotion additionally requires final dispositions, human-verified metadata and observations, complete researcher self-review, and SC-006 independent sample review. It creates a new immutable release and never silently omits a defective record.

### 6. Prepare and review a deterministic MySQL dry run

```powershell
python -m aia_dataset prepare-mysql --release-dir data/verified/releases/<release_id>
```

Expected result: `mysql-records.json` and `mysql-preparation-report.json` are generated in the release directory with stable order and hashes. No database writes occur. Missing destination values block preparation instead of being fabricated.

### 7. Load the frozen verified release and validate

```powershell
python -m aia_dataset import-mysql --verified-dir data/verified --release <release_id> --imported-by <researcher-id> --transactional
```

Expected result: only the named release that passed human verification and validation is loaded, and the complete release is loaded in a database transaction. Stable keys/upserts support idempotent retry; foreign-key, assessment/domain uniqueness, and row-count checks pass before commit. Any failure rolls back the release and reports the cause.

Post-load validation:

```text
Run the Feature 001 integrity, allowed-value, and provenance SQL checks,
including the Feature 002 revised non-disclosure and excerpt checks.
Confirm imported counts and release hashes match the frozen release manifest.
```

## Acceptance Scenarios

1. **Raw immutability**: Inventory and all subsequent commands leave every raw file's SHA-256 unchanged.
2. **Format coverage**: PDF and DOCX inputs are inventoried without conversion-in-place; other declared official formats follow the same policy.
3. **Fail-closed verification**: A pending or `needs_revision` observation causes promotion of the release to fail; no partial release is imported as verified.
4. **Evidence traceability**: Each positive or explicit-negative coded observation links to its source, exact excerpt, and precise location. Non-disclosure links to the source and reviewed scope without quotation.
5. **Status and quality independence**: Invalid tokens and status/quality combinations fail validation; unclear, unknown, and not-applicable have NULL quality and are not converted to zero in evidence-quality statistics.
6. **Cardinality**: Duplicate assessment-version/domain observations fail validation; each included assessment/version has exactly the eight canonical domains.
7. **Determinism**: Preparing the same frozen release twice produces identical row ordering, keys, hashes, and dry-run decisions.
8. **Database integrity**: Successful loading has no duplicate assessment/domain pairs, unresolved foreign keys, invalid versions, or provenance failures.

## Failure Handling

- Never edit raw files to make them easier to parse.
- If an original file is unreadable, keep it in the manifest, record the reason, mark the assessment disposition/status accordingly, and do not infer missing safeguards.
- If a URL or date is not published or cannot be verified, record it as unavailable with a reason; do not invent values.
- If a staging row is rejected, retain the rejection report and correct the staging data before re-validation; do not modify an already frozen verified release.
- If MySQL dry-run or transaction checks fail, do not bypass the gate; correct the schema mapping or verified data and prepare a new release.

## Reproducibility Record

Retain with each release:

- raw source manifest, filenames, dispositions, and SHA-256 hashes
- dataset contract and coding-rubric version
- extraction tool/version and extraction settings for any staging-derived text
- researcher/reviewer attribution and verification timestamps
- source locations, excerpts, reviewed scope, and rationale
- validation report, verified release manifest, and artifact hashes
- MySQL dry-run and import logs tied to the exact release ID
