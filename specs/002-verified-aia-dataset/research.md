# Research: Verified AIA Dataset

**Date**: 2026-11-28  
**Scope**: Planning decisions for a reproducible local source-to-verified-data workflow.

## Decisions

### 1. Preserve raw files and make source identity stable

**Decision**: Treat every file under `data/raw/aia_reports/` as immutable. Record a manifest row for each physical source file, including its unique, non-null internal project `source_id`, original filename, format, raw-file SHA-256, nullable official government identifier, department, assessment title, official URL, publication/update dates, version, disposition, and notes. Assign initial project IDs in deterministic filename order; on later inventories preserve all existing assignments and append the next unused ID for new files. Use `source_id` throughout source manifest, staging, verified data, evidence coding, and MySQL import; never derive it from or substitute it with an official ID, filename, or URL. Keep `official_source_id` separate and nullable.

**Rationale**: Filename/URL provenance alone is not a robust row key, and a government identifier is not guaranteed. A persistent project key satisfies record linkage without misrepresenting an invented value as an official ID. Hashes detect accidental source changes.

**Alternatives considered**:
- Use filename as the only identifier: rejected because renaming creates identity churn.
- Fabricate a government-like identifier: rejected because it misrepresents provenance.
- Recalculate keys from content hashes: rejected as the primary key because revised files would lose identity and hashes are integrity checks, not assessment identifiers.

### 2. Define inclusion and duplicates at both file and assessment levels

**Decision**: Inventory all 14 currently collected files with `pending_review`, then manually disposition each file as an official AIA/version, duplicate download, summary/annex, or non-assessment. A frozen verified release cannot contain pending dispositions. Include every distinct official assessment/version found in the corpus. Keep all physical files in the manifest, including duplicate downloads and excluded collateral. Link a separate `assessment_key` to one or more files representing the same published assessment/version; assign a new assessment key to a revised official version and retain supersession lineage.

**Rationale**: Corpus file count does not equal distinct assessment/version count. File disposition and assessment identity must therefore be independently auditable. A duplicate download does not become a second assessment, while a genuine revision must not be collapsed.

**Alternatives considered**:
- Include only the newest version: rejected because historical disclosures must remain reproducible.
- Count every file as a separate assessment: rejected because duplicate downloads and summaries would distort the dataset.
- Exclude all summaries/annexes from provenance: rejected because these may explain the publication trail, though they do not count as distinct assessment records unless an official version is represented.

### 2a. Resolve missing and conflicting dates

**Decision**: For each date field independently, keep the canonical value NULL when no date can be verified and record why. If verifiable sources conflict for the same date field, use the most recent verifiable date as the canonical value and retain every conflicting claim with its source ID, exact location, excerpt, and resolution note. Keep publication and update dates separate; do not use a value from one field to resolve the other.

**Rationale**: A NULL value avoids inventing precision when the source cannot be verified. Selecting the most recent verifiable claim gives a consistent rule for conflicts without discarding the evidence trail.

### 3. Accept original official formats; extraction is staging only

**Decision**: Support original PDF, JSON, DOCX, and other official formats without conversion in place. Optional format-specific extractors may create derived text under `data/staging/extraction/`, linked by `source_id` and raw hash. Extracted text and automatically parsed metadata are staging hints only and cannot directly become verified data.

**Rationale**: The collection includes PDF and DOCX now, and the spec allows other formats. Preserving originals and reviewable links prevents conversion from becoming the source of truth.

**Alternatives considered**:
- PDF-only: rejected because it excludes a collected DOCX source and any future official format.
- Convert all files to a single format and discard originals: rejected because it would destroy source fidelity.

### 3a. Use conservative local extraction libraries

**Decision**: Use `pypdf` and `python-docx` only to extract candidate text from current PDF/DOCX sources, and the Python standard library for JSON and CSV. Pin dependencies and record their versions/settings in each extraction manifest. Do not run OCR, classify text, or claim a document was fully searched when text extraction is incomplete; record unreadable pages and require manual review of the original.

**Rationale**: These narrow format-specific dependencies support the actual corpus while keeping processing local and transparent. Extraction failures must not be turned into not-disclosed findings.

**Alternatives considered**:
- OCR every report automatically: rejected because OCR errors can silently corrupt source evidence; future OCR needs a separate reviewed decision.
- Depend on a hosted conversion service: rejected because source material should stay within the local research workflow.
- Use a full-text AI classifier: prohibited by the specification.

### 4. Separate objective metadata capture from substantive interpretation

**Decision**: Permit mechanical extraction only for literal, objective facts such as file name/format, source URL captured from the manifest, explicitly printed department/title/system name, published impact level or score, dates, and version labels. Store the extracted value, original text/locator when available, extraction method/version, and a human-reviewed flag. Human reviewers must verify every metadata value. Purpose, decision context, affected population, personal-data-use classification, system boundary, human involvement/override, governance meaning, applicability, evidence status, quality, and uncertainty are manually determined. Automated extraction may surface candidate text for those fields, but may not classify or finalize it.

**Rationale**: Text extraction can identify literal strings but cannot reliably decide their substantive meaning or whether a governance claim is meaningful.

**Alternatives considered**:
- Automatically classify every field: rejected because it breaches the specification's human coding gate.
- Prohibit objective metadata assistance: rejected because the specification permits assisted extraction and it can reduce transcription effort without removing human accountability.

### 5. Use human-readable CSV plus explicit schemas for staging and verified data

**Decision**: Use UTF-8 CSV as the researcher-editable tabular format, with JSON Schema contracts for field names, allowed values, nullability, and row-level identifiers. Keep source inventory, objective assessment metadata, metadata field states/provenance, one-per-domain governance observations, and multiple excerpts in separate files. Use `source_id` and `assessment_key` in all relevant files. Use explicit UTF-8, ISO 8601 dates, stable column order, LF line endings, and deterministic sorting for generated outputs. Preserve a verification manifest with input hashes, contract version, output hashes, and generation timestamp/tool revision.

**Rationale**: CSV is easy to review and edit; schemas and manifest hashes add validation and reproducibility. Splitting excerpts prevents a single evidence field from silently discarding supporting passages.

**Alternatives considered**:
- One wide CSV: rejected because metadata, verification, and multiple evidence passages have different cardinalities.
- JSON-only editing: rejected as less convenient for manual review; JSON remains suitable for the verification manifest and schema definitions.
- Spreadsheet workbook as the canonical source: rejected because cell formatting and application-specific behavior complicate deterministic diffs and validation.

### 6. Define observation cardinality and evidence status/quality separately

**Decision**: Create exactly one governance observation per assessment version and each of the eight defined domains. Store each supporting passage in a separate excerpt row with its own location and quotation. For `not_disclosed`, store no fabricated quote; record the source sections/pages or full-report review scope searched. Status values use Feature 001 canonical tokens: `documented`, `absent`, `not_disclosed`, `unclear`, `unknown`, `not_applicable`.

Quality is separate and nullable: `0` for explicit absence or non-disclosure; `1` when a safeguard is mentioned without sufficient supporting detail; `2` when concrete supporting information is provided; `NULL` for unclear, unknown, and not-applicable observations. Documented observations normally have quality 1 or 2. Unclear and unknown observations require `uncertainty_flag=TRUE` and an explanatory note. Not-applicable observations require `is_applicable=FALSE` and a rationale. Never assign 0 merely because evidence is unclear or unknown; quality statistics exclude NULL values and filter to applicable observations.

**Rationale**: Fixed cardinality prevents duplicate evidence counting and makes domain coverage complete. Separate excerpts preserve detailed citations while domain-level judgments remain comparable. The stated quality rubric is applied to source support, not to real-world safeguard effectiveness.

**Alternatives considered**:
- One row per excerpt: rejected because it multiplies observations and biases domain counts.
- One excerpt only: rejected because it discards potentially conflicting or complementary evidence.
- Use zero as a sentinel for unclear/unknown/not-applicable: rejected because it conflates missing or uncertain evidence with explicit absence or non-disclosure and distorts quality statistics.

### 7. Gate promotion and MySQL loading on human verification

**Decision**: Staging rows are not eligible for import. An assessment and its eight domain observations become verified only when a human has reviewed required metadata and all observation status/quality/applicability decisions against the original, entered reviewer attribution and timestamp, and passed structural validation. Import preparation selects only records with verified state, resolved identifiers, and passing validation. Load deterministically in a transaction using stable natural keys/upserts where safe, preserve assessment versions, and log source/output hashes and affected IDs. Re-running the same verified release must not create duplicate departments, systems, assessments, or observations.

**Rationale**: Human review is a substantive requirement, not a post-import audit. Deterministic identifiers and explicit version keys make repeated preparation idempotent.

**Alternatives considered**:
- Import staging and mark rows later: rejected because unverified research judgments would enter the authoritative database.
- Delete/reload all tables: rejected because Feature 001 may contain other records and historical versions must remain stable.

### 8. Add only schema support required by real source/data-contract gaps

**Decision**: Feature 001 remains the authoritative base schema, but its current schema does not losslessly represent the required dataset. Plan a minimal additive migration that:

- adds a source-file registry for stable `source_id`, filename, format, official URL/identifier, dates, version, raw hash, and disposition;
- links assessments to source records and adds assessment score/update metadata;
- adds a one-to-one assessment-context table for structured purpose, decision, population, personal-data-use, human-involvement, and override facts;
- stores per-field metadata disclosure states and cited provenance so nulls cannot conceal whether information was not disclosed or could not be determined;
- adds evidence-excerpt child rows so one observation can cite multiple source passages while retaining source location per excerpt;
- adds an import/verification release record or equivalent load provenance;
- adds explicit verification state to imported evidence rows;
- adds a unique constraint for one observation per assessment/domain after duplicates are detected and resolved;
- adjusts provenance validation to allow a `not_disclosed` record to cite the reviewed source and reviewed scope without requiring a fabricated quotation; and
- makes evidence quality nullable for unclear, unknown, and not-applicable observations, and excludes non-applicable observations from quality comparisons;
- requires uncertainty flags/notes for unclear and unknown statuses; and
- preserves existing quality aggregates unchanged; Feature 002 does not modify aggregate queries or perform statistical analysis.

Migration implementation is conditional on confirming the fields against actual source review, but these gaps are already visible in the Feature 001 DDL: assessments have no score or update date; evidence has one excerpt/location and no source-file ID; there is no structured source manifest or verification state; and no uniqueness constraint covers assessment/domain. Do not modify or replace Feature 001's existing entities or analytical views unnecessarily.

**Rationale**: Keeping extra required values only in sidecar CSVs would violate lossless MySQL readiness. A bounded extension preserves required provenance and review data while leaving the base model intact.

**Alternatives considered**:
- Force required values into `researcher_notes` or `system_description`: rejected because the values would become unstructured and unvalidatable.
- Keep multiple passages in one concatenated excerpt field: rejected because precise passage-level citation and independently reviewable excerpts would be lost.
- Avoid all schema changes: rejected because current tables cannot represent the required fields without loss.

## Feature 001 Compatibility Findings

| Requirement | Existing Feature 001 support | Planning treatment |
|---|---|---|
| Departments and systems | `departments`, `ai_systems` tables exist | Reuse existing entities; structured fields beyond name/description may require additive columns. |
| Assessment URL, publication date, version, impact level | `assessments` supports these | Map directly; preserve version lineage using `supersedes_assessment_id`. |
| Score and last-updated date | No dedicated columns | Add fields after source review confirms source shape. |
| Source ID, filename, format, raw hash, disposition | No source-file registry | Add source registry and assessment-to-source relationship. |
| System purpose, decision, population, personal-data use, human involvement/override | Only free-text `system_description` and no structured decision/population fields | Add an `assessment_context` record per assessment version; preserve these time/version-dependent facts without overloading `system_description`. |
| One observation per domain | DDL has no uniqueness constraint | Validate preexisting duplicates; resolve before adding unique key. |
| Multiple supporting excerpts and locations | One excerpt and one locator per evidence row | Add excerpt child table; keep a primary excerpt in existing columns only if backward compatibility requires it. |
| Human verification | Reviewer/time columns exist, no verification state | Add explicit state to staging/verified contract; import only verified records. Add DB state only if retained after import is required. |
| `not_disclosed` search scope | Current provenance SQL expects null URL/location/excerpt, contrary to source traceability requirement | Supersede with validation that source URL and reviewed scope are required, quote is optional only for non-disclosure. |
| Nullable quality for uncertain/N/A | Existing `safeguard_evidence.evidence_quality` is `TINYINT NOT NULL` | Additively alter to nullable; use NULL for unclear, unknown, and not-applicable while retaining status, uncertainty, and applicability independently. |
| Existing quality views | Feature 002 excludes statistical analysis and changes to existing aggregate queries | Preserve Feature 001 aggregate queries unchanged; the dataset retains NULL quality and applicability so later, separately scoped analysis can treat these states correctly. |

## Import and Validation Approach

Validation is layered and fail-closed:

1. **Raw inventory**: Each raw file has a source ID, supported format, raw hash, source URL or explicit unavailable reason, and disposition.
2. **Staging structure**: Schema validation checks required columns, allowed tokens, dates, references, unique keys, exactly eight domains per included assessment/version, and evidence-to-assessment relationships.
3. **Evidence rules**: Check status/quality combinations, NULL quality for unclear/unknown/not-applicable, required uncertainty fields for unclear/unknown, non-applicable flag/note, excerpt requirements, and reviewed-scope evidence for non-disclosure.
4. **Human gate**: Reject any row lacking reviewer attribution, verification timestamp/state, or original-source review.
5. **Compatibility gate**: Check destination mapping, field lengths, allowed impact/status/domain values, unique department/system/assessment natural keys, and version links.
6. **Import dry run**: Produce deterministic row counts and a proposed insert/update report without writes.
7. **Transactional import**: Load only the frozen verified release, validate foreign keys and uniqueness, record imported release/hash, then commit. Any validation or SQL error rolls back the release.
8. **Post-load checks**: Run integrity, allowed-value, version, source-provenance, duplicate-observation, and imported-row count checks.

No staging record is ever considered eligible solely because it passes structural validation.

## Researcher Workflow

1. Freeze and hash the raw corpus; make no changes to originals.
2. Assign/confirm persistent project source IDs and record every file in the source manifest.
3. Manually classify file disposition and link duplicate downloads, supplements, summaries, and genuine published versions.
4. Optionally extract objective metadata into staging; human-check every candidate value against the original.
5. A researcher manually codes one row per domain per assessment/version and records evidence status, quality, uncertainty, applicability, notes, and verification state.
6. Attach every relevant excerpt and exact source location; for non-disclosure, document what source sections were reviewed.
7. A second researcher samples and independently checks the coding rationale and source citations; resolve disagreements before verification.
8. Run validation, resolve every error, freeze the verified release, and produce the MySQL dry-run report.
9. Load only the verified release through the deterministic transactional import and retain the release manifest and validation results.

## Deferred to Implementation

- Confirm PDF/DOCX extraction fidelity on the corpus and pin the selected `pypdf`/`python-docx` versions and settings.
- Confirm treatment of fields absent from a particular report and source URL availability during file-by-file inventory.
- Confirm MySQL development connection/test strategy without committing credentials or requiring access to production data.
