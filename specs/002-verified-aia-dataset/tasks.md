---
description: "Implementation tasks for Feature 002: Verified AIA Dataset"
---

# Tasks: Verified AIA Dataset

**Input**: Design documents from `specs/002-verified-aia-dataset/`

**Prerequisites**: `plan.md`, `spec.md`, `research.md`, `data-model.md`, `quickstart.md`, and `contracts/`

**Tests**: Include the unit, contract, and disposable-MySQL integration tests promised in `plan.md`. These verify data handling and gates; substantive governance coding remains human work.

**Organization**: Tasks are grouped by the three user stories in `spec.md`; each story has a stated independent completion criterion.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel with other marked tasks because it edits an independent file and has no incomplete prerequisite.
- **[Story]**: User-story label for tasks in story phases.
- Every task names concrete implementation, test, or documentation paths.

## Phase 1: Setup

**Purpose**: Establish staging and verified-data locations and the local Python package without changing any raw source documents.

- [X] T001 [P] Create `data/staging/README.md` documenting that staging files and extracted text are unverified derivatives linked to source IDs.
- [X] T002 [P] Create `data/verified/README.md` documenting release immutability, verification expectations, and that only validated verified records belong there.
- [X] T003 Initialize the Python 3.11+ package and pin required local dependencies in `pyproject.toml`; expose the planned `src/aia_dataset/` command entry point without adding network, ML, or LLM services.

---

## Phase 2: Foundational

**Purpose**: Provide shared contract validation and the scoped Feature 001 compatibility foundation required by the user stories.

**⚠️ CRITICAL**: Complete this phase before implementing user-story workflows.

- [X] T004 Create `src/aia_dataset/contracts.py` to load and validate records against the JSON Schemas in `specs/002-verified-aia-dataset/contracts/`, reporting schema and file/row locations for errors.
- [X] T005 Create shared CSV/JSON reading, deterministic serialization, and validation-error reporting helpers in `src/aia_dataset/io.py` for UTF-8 data and stable output ordering.
- [X] T006 Create `specs/002-verified-aia-dataset/sql/migrations/001_verified_aia_dataset.sql` as a minimal additive Feature 001 migration for source identity, assessment context and metadata provenance, multiple evidence excerpts, verification/release provenance, observation uniqueness, and nullable quality; preserve existing tables and aggregate queries unchanged. Verify the migration contains no statistical queries or aggregate changes.

**Checkpoint**: Shared contracts and compatibility constraints are ready; user-story work can proceed according to the dependencies below.

---

## Phase 3: User Story 1 - Review a complete, curated assessment record (Priority: P1)

**Goal**: Inventory every physical source with a stable project ID and create source-linked, reviewable assessment metadata without modifying raw files or inferring missing values.

**Independent Test**: From `data/raw/aia_reports/`, produce a manifest with one record per file and stable unique IDs; confirm filenames and hashes match the raw files, dispositions are explicit, and metadata candidates remain traceable and pending human confirmation.

### Implementation for User Story 1

- [X] T007 [P] [US1] Align `specs/002-verified-aia-dataset/contracts/source-manifest.schema.json` with the full manifest contract: unique internal `source_id`, nullable separate `official_source_id`, filename, format, department, assessment title, official URL or unavailable reason, dates, version, raw hash, disposition, and notes.
- [X] T008 [US1] Implement `src/aia_dataset/inventory.py` to inventory `data/raw/aia_reports/`, assign initial IDs deterministically, preserve existing IDs on later runs, append IDs for new files, calculate raw SHA-256 hashes, and write `data/staging/source_manifest.csv` without editing source files.
- [X] T009 [US1] Populate `data/staging/source_manifest.csv` for every currently collected raw file with stable IDs, filenames, formats, hashes, source metadata where verifiable, and explicit pending disposition or documented unavailability; do not fabricate official identifiers or URLs.
- [X] T010 [US1] Add raw-source and manifest checks to `src/aia_dataset/validate_dataset.py` for file existence, one manifest row per raw filename, unique non-null source IDs, filename/format agreement, URL or unavailable reason, and unchanged source hashes.
- [X] T011 [P] [US1] Create structured staging templates `data/staging/departments.csv`, `data/staging/ai_systems.csv`, and `data/staging/assessments.csv` with contracts `specs/002-verified-aia-dataset/contracts/department.schema.json`, `specs/002-verified-aia-dataset/contracts/ai-system.schema.json`, and `specs/002-verified-aia-dataset/contracts/assessment.schema.json`, covering the fields defined in `data-model.md`.
- [X] T012 [US1] Implement `src/aia_dataset/extract_metadata.py` to place explicitly stated objective metadata candidates in staging, including system name, impact level, score, dates, version, and literal department/title; support the collected PDF/DOCX files and JSON, and inventory other declared official formats for manual review without guessing or scraping.
- [X] T013 [US1] Create `data/staging/metadata_field_states.csv` and align `specs/002-verified-aia-dataset/contracts/metadata-field-state.schema.json` to record per-assessment field status, source ID, locator, excerpt, and explanation for unavailable, unknown, or undisclosed values.
- [X] T014 [US1] Extend `src/aia_dataset/validate_dataset.py` to reject unresolved source references, duplicate physical-source entries, duplicate assessment identities, invalid system/assessment relationships, and unlinked versions; for conflicting verifiable claims to the same date field, select the most recent date, preserve every claim's source/location, and leave the canonical date NULL with a reason when none is verifiable.
- [X] T015 [P] [US1] Create `docs/aia-dataset/source-selection.md` documenting the collected-corpus inclusion criteria, disposition values, duplicate/supplement/version rules, stable ID policy, official source provenance, and treatment of unreadable or incomplete reports.

### Tests for User Story 1

- [X] T016 [P] [US1] Create `tests/test_inventory.py` to verify deterministic initial IDs, preserved IDs on re-inventory, appended IDs for new files, manifest-to-filesystem correspondence, and unchanged raw-file hashes.
- [X] T017 [P] [US1] Create `tests/test_extract_metadata.py` to verify supported-format extraction produces source-linked, pending objective candidates and never assigns governance status, quality, uncertainty, or applicability.
- [X] T018 [US1] Create `tests/test_validate_dataset.py` cases for missing/raw duplicate files, duplicate or null source IDs, URL-unavailable reasons, orphan references, duplicate assessments, inconsistent version relationships, null date when no date is verifiable, and latest-verifiable-date selection with all conflicting claims retained.

**Checkpoint**: Every raw file has a source identity and disposition, and assessment metadata is source-linked and distinguishable from human-confirmed research facts.

---

## Phase 4: User Story 2 - Code governance evidence without conflating evidence states (Priority: P1)

**Goal**: Provide a human-facing, source-traceable coding structure for the eight safeguard domains with independent status, quality, uncertainty, and applicability fields.

**Independent Test**: The staging contracts and validator accept only the defined domain/status values and valid status-quality combinations, preserve supporting excerpts and locations, and reject missing disclosure represented as explicit absence.

### Implementation for User Story 2

- [X] T019 [P] [US2] Define the eight canonical domain codes, display labels, and stable ordering in `src/aia_dataset/domains.py` and use the same definitions for staging validation and the verified domain output.
- [X] T020 [US2] Create the human-editable `data/staging/safeguard_observations.csv` template and align `specs/002-verified-aia-dataset/contracts/safeguard-observation.schema.json` to require source ID, assessment key, domain, status, nullable quality, uncertainty, applicability, notes, and pending verification state.
- [X] T021 [P] [US2] Create `data/staging/evidence_excerpts.csv` and align `specs/002-verified-aia-dataset/contracts/evidence-excerpt.schema.json` to preserve each excerpt, source ID, observation key, and precise page/question/section or equivalent location.
- [X] T022 [P] [US2] Create `docs/aia-dataset/coding-guide.md` defining all eight domains, six evidence statuses, the 0/1/2 quality rubric, uncertainty and applicability as separate dimensions, excerpt rules, and the prohibition on inferring safeguard absence from silence.
- [X] T023 [US2] Implement evidence status/quality/uncertainty/applicability checks in `src/aia_dataset/validate_dataset.py`: documented quality 1 or 2; absent and not-disclosed quality 0; unclear and unknown NULL quality with uncertainty true and a note; not-applicable NULL quality with `is_applicable=false` and a rationale.
- [X] T024 [US2] Implement evidence provenance, excerpt, and observation-cardinality checks in `src/aia_dataset/validate_dataset.py`: one observation per assessment/domain, required cited excerpts and locations for documented, explicit-absence, and unclear evidence, reviewed scope without fabricated excerpts for not-disclosed evidence, and no duplicate excerpts or orphan evidence rows.

### Tests for User Story 2

- [X] T025 [P] [US2] Create `tests/test_contracts.py` to validate all source, metadata, observation, excerpt, verified-release, and MySQL-record schemas against valid and invalid fixture records in `tests/fixtures/`.
- [X] T026 [US2] Create `tests/test_evidence_validation.py` covering all six status values, allowed quality/null combinations, uncertainty and applicability requirements, excerpt/provenance rules, duplicate observations, and the eight-domain cardinality rule.

**Checkpoint**: Researchers can manually code and validate all eight domains while retaining separate evidence status, quality, uncertainty, applicability, excerpts, and source locations.

---

## Phase 5: User Story 3 - Independently verify and reuse coded records (Priority: P2)

**Goal**: Require documented human review before promotion and create traceable, deterministic, Feature 001-compatible verified outputs and transactional MySQL imports.

**Independent Test**: Pending or needs-revision records and releases without the required independent sample review are rejected; only a human-verified and validated release is imported, and its load occurs within a database transaction.

### Implementation for User Story 3

- [X] T027 [US3] Implement the human verification and fail-closed promotion lifecycle in `src/aia_dataset/promote_verified.py`; require a completed researcher methodology/provenance self-review from `data/staging/self_review.json`, plus verified metadata and all eight verified domain observations with reviewer attribution/timestamps, before freezing any release.
- [X] T028 [US3] Generate each verified department and system projection under `data/verified/releases/<release_id>/departments.csv` and `data/verified/releases/<release_id>/ai_systems.csv`, preserving stable keys and references and mapping fields to Feature 001 entities without fabricating required values.
- [X] T029 [US3] Generate `data/verified/releases/<release_id>/assessments.csv`, `assessment_sources.csv`, `assessment_context.csv`, and `metadata_field_states.csv` from the verified release, retaining source IDs, dates, scores, version lineage, metadata states, and provenance.
- [X] T030 [US3] Generate `data/verified/releases/<release_id>/safeguard_domains.csv`, `safeguard_evidence.csv`, and `evidence_excerpts.csv` with one observation per assessment/domain and all separately cited excerpts.
- [X] T031 [US3] Create `data/staging/independent_review.csv` and `docs/aia-dataset/independent-review.md` for SC-006: require a reviewer distinct from the original coder to review at least one observation from each of the eight domains (or every observation when fewer than eight exist), recording the observation key, independent status/quality/applicability, source locator, coding-guide version, reproducibility outcome, rationale, reviewer, and disagreement resolution.
- [X] T032 [US3] Extend `src/aia_dataset/validate_dataset.py` and `src/aia_dataset/promote_verified.py` to reject a release unless the independent review includes the SC-006 sampling threshold, reviewer attribution distinct from the original coder, cited source locations, coding-guide reference, reproducibility outcome, documented rationale, and resolved disagreements; retain review records with the release.
- [X] T033 [US3] Extend `src/aia_dataset/validate_dataset.py` with Feature 001 compatibility checks for allowed values, key relationships, unresolved required fields, source provenance, version links/cycles, one current version per system, and all additive migration mappings.
- [X] T034 [US3] Implement `src/aia_dataset/prepare_mysql.py` to accept only a frozen release that passes metadata, evidence, and independent-review gates, then produce deterministic `mysql-records.json` and `mysql-preparation-report.json` inside `data/verified/releases/<release_id>/`.
- [X] T035 [US3] Implement `src/aia_dataset/import_mysql.py` to transactionally load only the named verified release into Feature 001 plus the additive migration, reject staging/unverified records, record imported release/hash/affected IDs, verify foreign keys and uniqueness before commit, roll back on any error, and use stable keys/upserts to make re-import idempotent.
- [X] T036 [US3] Create `data/verified/releases/<release_id>/verification_manifest.json` during promotion with source/input hashes, output hashes, row counts, contract and tool versions, researcher self-review and reviewer/verification provenance, independent-review summary, and validation result; ensure identical frozen inputs produce deterministic record ordering and output hashes. Record subsequent import outcome separately in the MySQL import log.
- [X] T037 [P] [US3] Create `docs/aia-dataset/verification-workflow.md` describing the methodology/provenance self-review recorded in `data/verified/verification_manifest.json`, metadata and evidence review, second-researcher sample review, reviewer attribution, correction/re-review states, release approval, and fail-closed promotion requirements.
- [X] T038 [P] [US3] Create `docs/aia-dataset/staging-to-verified.md` documenting the staging templates, validation gates, handling of rejected rows, release immutability, and reproducibility artifacts.
- [X] T039 [P] [US3] Create `docs/aia-dataset/mysql-import.md` documenting Feature 001 mappings, additive migration, verified-only transactional import, dry-run outputs, unresolved-field behavior, rollback, idempotency, and credential handling.

### Tests for User Story 3

- [X] T040 [US3] Create `tests/test_promotion.py` to verify SC-006's second-reviewer sampling threshold (one observation per domain, or every observation when fewer than eight exist), distinct reviewer attribution, independent coding, cited source/location, coding-guide reference, reproducibility outcome, rationale, and resolved disagreements; also verify incomplete/unverified metadata or evidence and failed validation prevent promotion.
- [X] T041 [US3] Create `tests/test_prepare_mysql.py` to verify only frozen verified releases are accepted and repeated preparation produces identical ordering, keys, hashes, and dry-run decisions.
- [X] T042 [US3] Create `tests/integration/test_mysql_import.py` to apply the additive migration and verify verified-only import, foreign keys, assessment/domain uniqueness, idempotent re-import, quality NULL behavior, and transaction rollback on a forced database error using a disposable MySQL 8 database.

**Checkpoint**: Verified outputs are human-reviewed, independently sampled, reproducible, losslessly mapped or explicitly blocked, and transactionally imported only after all gates pass.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Align researcher documentation with the implemented workflow and preserve the feature's scope boundaries.

- [X] T043 [P] Update `specs/002-verified-aia-dataset/quickstart.md` to match implemented inventory, metadata staging, coding, validation, independent review, promotion, deterministic preparation, and transactional verified-only import commands.
- [X] T044 [P] Create `docs/aia-dataset/README.md` linking source-selection, coding, verification, independent-review, staging-to-verified, and MySQL-import guides and explicitly excluding additional scraping, statistical analysis, Power BI, ML, and LLM classification.
- [ ] T045 Run the documented `quickstart.md` workflow against synthetic fixtures and a disposable MySQL 8 database; record the command/results in `tests/quickstart-validation.json` without copying source-document contents into test artifacts.

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies; T001 and T002 may run in parallel.
- **Foundational (Phase 2)**: Depends on Setup; T004/T005 establish shared data handling and T006 defines only necessary additive compatibility support.
- **User Story 1 (Phase 3)**: Depends on Foundational; creates stable source/assessment identities and objective metadata needed by later coding.
- **User Story 2 (Phase 4)**: Depends on User Story 1 source and assessment keys; its domain guide and excerpt contract can be developed in parallel once those identities are defined.
- **User Story 3 (Phase 5)**: Depends on verified metadata from User Story 1 and completed observations from User Story 2.
- **Polish (Phase 6)**: Depends on all story workflows so documentation reflects actual commands and file outputs.

### User Story Dependencies

- **User Story 1 (P1)**: Starts after the foundational phase; no dependency on another user story.
- **User Story 2 (P1)**: Requires `source_id` and `assessment_key` definitions from User Story 1.
- **User Story 3 (P2)**: Requires verified metadata from User Story 1, human-coded observations from User Story 2, and the independent review required by SC-006 before release/import.

### Parallel Opportunities

- Setup tasks T001 and T002 create independent directory guidance files.
- In User Story 1, T007 and T011 define independent contracts/templates; T015 is independent documentation. Do not execute inventory/extraction before their contracts and stable-ID behavior are established.
- In User Story 2, T019, T021, and T022 work on independent files; observation and excerpt templates must agree on keys before validation.
- In User Story 3, T028 can proceed independently from the review guide T031 after field mappings are settled; documentation tasks T037-T039 can be drafted independently.
- Do not parallelize edits to `src/aia_dataset/validate_dataset.py` across T010, T014, T023, T024, T032, and T033; integrate them sequentially.

### Parallel Example: User Story 2

```text
Task: T019 Define canonical domains in src/aia_dataset/domains.py
Task: T021 Create the evidence excerpt template and contract
Task: T022 Write docs/aia-dataset/coding-guide.md
```

### Parallel Example: User Story 3

```text
Task: T028 Generate department and system projections
Task: T037 Write docs/aia-dataset/verification-workflow.md
Task: T038 Write docs/aia-dataset/staging-to-verified.md
Task: T039 Write docs/aia-dataset/mysql-import.md
```

## Implementation Strategy

### MVP First

1. Complete Setup and Foundational tasks.
2. Complete User Story 1 to obtain a stable, dispositioned source manifest and verified assessment metadata.
3. **MVP checkpoint**: review source provenance, metadata states, versions, and raw-file integrity before extending the dataset to safeguard coding.

### Incremental Delivery

1. Complete User Story 2 after source and assessment identities are stable; validate evidence status, quality, uncertainty, applicability, excerpts, and domain cardinality.
2. Complete User Story 3 only after metadata, all eight human-reviewed domain observations, and the SC-006 independent sample review pass validation.
3. Prepare and transactionally import only the frozen verified release; any validation or database failure must prevent commit and preserve the prior release.
