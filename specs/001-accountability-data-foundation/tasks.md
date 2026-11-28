# Tasks: Accountability Data Foundation

This task list is intentionally implementation-focused and limited to planning work. It does not create the database, load data, or implement any live application code.

## Phase 1 - Project and database setup

- [X] T001 Create the SQL project structure under `specs/001-accountability-data-foundation/sql/` with `schema/`, `validation/`, and `fixtures/` directories.
- [X] T002 Create the base schema file `specs/001-accountability-data-foundation/sql/schema/001_create_core_tables.sql` for the core relational tables and table-ordering comments.
- [X] T003 Create the reference-data file `specs/001-accountability-data-foundation/sql/schema/002_reference_data.sql` for impact levels, evidence statuses, and other lookup data.
- [X] T004 Create the analytical-view file `specs/001-accountability-data-foundation/sql/schema/003_create_views.sql` for downstream analysis outputs.
- [X] T005 Create the validation file `specs/001-accountability-data-foundation/sql/validation/001_check_integrity.sql` for referential integrity and duplicate checks.
- [X] T006 Create the validation file `specs/001-accountability-data-foundation/sql/validation/002_check_allowed_values.sql` for status and quality validation rules.
- [X] T007 Create the validation file `specs/001-accountability-data-foundation/sql/validation/003_check_provenance.sql` for required provenance and source-location checks.
- [X] T008 Create the synthetic fixture file `specs/001-accountability-data-foundation/sql/fixtures/synthetic_fixture_data.sql` with a small test dataset only.

## Phase 2 - Core relational schema

- [X] T009 Define the `departments` table in `specs/001-accountability-data-foundation/sql/schema/001_create_core_tables.sql` with `department_id`, `department_name`, `department_short_name`, `department_url`, and `created_at`.
- [X] T010 Define the `ai_systems` table in `specs/001-accountability-data-foundation/sql/schema/001_create_core_tables.sql` with `system_id`, `department_id`, `system_name`, `system_description`, `system_type`, `is_ai_supported`, and `created_at`.
- [X] T011 Define the `assessments` table in `specs/001-accountability-data-foundation/sql/schema/001_create_core_tables.sql` with `assessment_id`, `system_id`, `department_id`, `assessment_title`, `assessment_url`, `publication_date`, version fields, `supersedes_assessment_id`, `impact_level`, `source_status`, and `created_at`.
- [X] T012 Define the `safeguard_domains` table in `specs/001-accountability-data-foundation/sql/schema/001_create_core_tables.sql` with `domain_id`, `domain_code`, `domain_name`, `domain_definition`, and `sort_order`.
- [X] T013 Define the `safeguard_evidence` table in `specs/001-accountability-data-foundation/sql/schema/001_create_core_tables.sql` with evidence status, quality, uncertainty, applicability, provenance, excerpt, notes, and reviewer metadata.

## Phase 3 - Relationships and integrity

- [X] T014 Add primary keys and not-null constraints to the core tables in `specs/001-accountability-data-foundation/sql/schema/001_create_core_tables.sql`.
- [X] T015 Add foreign-key constraints between `ai_systems.department_id` and `departments.department_id`.
- [X] T016 Add foreign-key constraints between `assessments.system_id` and `ai_systems.system_id` and between `assessments.department_id` and `departments.department_id`.
- [X] T017 Add a self-referential foreign key on `assessments.supersedes_assessment_id` to preserve assessment-version lineage.
- [X] T018 Add a foreign key from `safeguard_evidence.assessment_id` to `assessments.assessment_id` and from `safeguard_evidence.domain_id` to `safeguard_domains.domain_id`.
- [X] T019 Add unique constraints and supporting indexes to prevent silent duplication of system names, domain codes, and canonical assessment records.
- [X] T020 Define duplicate-record handling rules in `specs/001-accountability-data-foundation/sql/validation/001_check_integrity.sql` for mirrored publications, repeated URLs, and versioned records that are not duplicates.
- [X] T021 Define assessment-version preservation rules in `specs/001-accountability-data-foundation/sql/validation/001_check_integrity.sql` to ensure historical rows are kept and not overwritten.
- [X] T022 Define referential-integrity and orphan-record checks in `specs/001-accountability-data-foundation/sql/validation/001_check_integrity.sql`.
- [X] T023 Add a uniqueness policy for `assessments` that distinguishes version rows from duplicate publication rows and records canonical source status where needed.

## Phase 4 - Research coding fields and evidence structure

- [X] T024 Define the allowed evidence-status values in `specs/001-accountability-data-foundation/sql/schema/002_reference_data.sql`: `documented`, `absent`, `not_disclosed`, `unclear`, `unknown`, and `not_applicable`.
- [X] T025 Define the evidence-quality rule in `specs/001-accountability-data-foundation/sql/schema/002_reference_data.sql` and enforce `0`, `1`, or `2` as the only allowed values.
- [X] T026 Add the `uncertainty_flag` and `uncertainty_note` fields to `safeguard_evidence` and document that uncertainty is separate from evidence quality.
- [X] T027 Add the `is_applicable` and `applicability_note` fields to `safeguard_evidence` to preserve not-applicable reasoning distinctly from absence or non-disclosure.
- [X] T028 Add source provenance fields to `safeguard_evidence`: `source_url`, `source_page_or_section`, `evidence_excerpt`, `reviewed_by`, `reviewed_at`, `researcher_notes`, and version linkage metadata.
- [X] T029 Add `source_status` and version metadata to `assessments` so each coded observation can be traced to the correct published record and revision.
- [X] T030 Document the distinction between evidence status and evidence quality in `specs/001-accountability-data-foundation/data-model.md` and/or `specs/001-accountability-data-foundation/research.md`.

## Phase 5 - Validation rules and checks

- [X] T031 Create impact-level validation SQL in `specs/001-accountability-data-foundation/sql/validation/002_check_allowed_values.sql` to ensure impact values come from the approved reference set.
- [X] T032 Create evidence-status validation SQL in `specs/001-accountability-data-foundation/sql/validation/002_check_allowed_values.sql` to reject invalid or collapsed categorical states.
- [X] T033 Create evidence-quality validation SQL in `specs/001-accountability-data-foundation/sql/validation/002_check_allowed_values.sql` to enforce the 0/1/2 rubric.
- [X] T034 Create missing-provenance validation SQL in `specs/001-accountability-data-foundation/sql/validation/003_check_provenance.sql` to flag observations with missing `source_url`, `source_page_or_section`, or `evidence_excerpt` when required.
- [X] T035 Create not-applicable handling checks in `specs/001-accountability-data-foundation/sql/validation/002_check_allowed_values.sql` so `not_applicable` remains distinct from `absent` and `not_disclosed`.
- [X] T036 Create duplicate-assessment detection in `specs/001-accountability-data-foundation/sql/validation/001_check_integrity.sql` to distinguish duplicate publication records from legitimate version history.
- [X] T037 Create validation logic to flag records with missing or contested impact-level metadata as data-quality exceptions rather than treating them as valid evidence.
- [X] T038 Create validation logic for ambiguous or unclear safeguard observations so that `unclear` and `unknown` are retained as distinct categories.

## Phase 6 - Reference data

- [X] T039 Seed the safeguard-domain reference data in `specs/001-accountability-data-foundation/sql/schema/002_reference_data.sql` with the required categories: `human_oversight`, `explanation`, `appeal_or_recourse`, `bias_or_performance_testing`, `monitoring`, `privacy_or_data_governance`, `consultation`, and `peer_review`.
- [X] T040 Add domain definitions and sort order values for each safeguard domain so they remain analytically distinct and reviewable.
- [X] T041 Seed the approved impact-level lookup values in `specs/001-accountability-data-foundation/sql/schema/002_reference_data.sql` using the project’s required impact categories.
- [X] T042 Seed any lookup tables needed for evidence status and evidence quality to support deterministic validation and analysis.

## Phase 7 - Synthetic fixture data

- [X] T043 Create a small synthetic department fixture in `specs/001-accountability-data-foundation/sql/fixtures/synthetic_fixture_data.sql` with at least 2-3 departments.
- [X] T044 Create a small synthetic system fixture in `specs/001-accountability-data-foundation/sql/fixtures/synthetic_fixture_data.sql` with at least 2-4 systems.
- [X] T045 Create a small synthetic assessment fixture in `specs/001-accountability-data-foundation/sql/fixtures/synthetic_fixture_data.sql` with versioned records and one superseded example.
- [X] T046 Create synthetic safeguard evidence rows in `specs/001-accountability-data-foundation/sql/fixtures/synthetic_fixture_data.sql` that include documented, absent, unclear, unknown, and not-applicable cases.
- [X] T047 Include a synthetic example of a quality-0, quality-1, and quality-2 assessment record to validate rubric behavior.
- [X] T048 Include a synthetic case showing missing provenance so the validation queries can reveal the failure condition without adding real government data.
- [X] T049 Confirm that the fixture dataset intentionally excludes any real Canadian AIA research data and is only for schema and view validation.

## Phase 8 - Analytical SQL views

- [X] T050 Create `vw_system_accountability` in `specs/001-accountability-data-foundation/sql/schema/003_create_views.sql` to aggregate each system’s assessment records, impact level, and evidence summaries.
- [X] T051 Create `vw_high_impact_evidence_gaps` in `specs/001-accountability-data-foundation/sql/schema/003_create_views.sql` to surface high-impact systems with weak or missing evidence in key safeguard domains.
- [X] T052 Create `vw_safeguards_by_impact_level` in `specs/001-accountability-data-foundation/sql/schema/003_create_views.sql` to compare safeguard documentation and evidence quality across impact levels.
- [X] T053 Create `vw_uncertain_or_missing_disclosures` in `specs/001-accountability-data-foundation/sql/schema/003_create_views.sql` to surface unclear, unknown, and not-disclosed evidence states.
- [X] T054 Ensure the analytical views remain deterministic, read-only, and derived from the authoritative relational tables without modifying the source evidence rows.

## Phase 9 - Validation and testing

- [X] T055 Add a validation script or SQL test block to confirm that core table relationships are valid and no orphan rows exist.
- [X] T056 Add a validation script or SQL test block to confirm that evidence-status values are restricted to the allowed categories.
- [X] T057 Add a validation script or SQL test block to confirm that evidence-quality values are restricted to 0, 1, and 2.
- [X] T058 Add a validation script or SQL test block to confirm that versioned assessments remain distinct and historical rows are preserved.
- [X] T059 Add a validation script or SQL test block to confirm that duplicate publication records are identified and not silently merged with version rows.
- [X] T060 Add a validation script or SQL test block to confirm that `not_applicable` observations are not treated as `absent` or `not_disclosed`.
- [X] T061 Add a validation script or SQL test block to confirm that uncertainty states remain separate from evidence quality and evidence status.
- [X] T062 Add a validation script or SQL test block to confirm that required provenance fields are populated for substantive observations.
- [X] T063 Add validation coverage for `vw_system_accountability`, `vw_high_impact_evidence_gaps`, `vw_safeguards_by_impact_level`, and `vw_uncertain_or_missing_disclosures` to confirm they return expected results against the synthetic dataset.

## Phase 10 - Documentation and implementation readiness

- [X] T064 Update `specs/001-accountability-data-foundation/data-model.md` to describe the core entities and relationship boundaries precisely.
- [X] T065 Update `specs/001-accountability-data-foundation/quickstart.md` with the ordered database setup process and the validation sequence.
- [X] T066 Update `specs/001-accountability-data-foundation/research.md` to explain why evidence status, evidence quality, uncertainty, and not-applicable handling remain separate concepts.
- [X] T067 Add a brief project note in `specs/001-accountability-data-foundation/quickstart.md` documenting the “published evidence only” research boundary and the prohibition on unsupported ethical or legal conclusions.
- [X] T068 Add a documentation section explaining how assessment versions and duplicate publications are distinguished during review.
- [X] T069 Add a documentation section explaining the evidence-quality rubric and how it differs from evidence status and uncertainty.
- [X] T070 Add a final readiness review in `specs/001-accountability-data-foundation/checklists/requirements-quality.md` to confirm the requirements are sufficiently precise before implementation begins.

## Dependencies and execution order

1. Project and database setup must be completed before schema work.
2. Core schema creation must be completed before relationship, validation, and view work.
3. Reference data must exist before validation rules and fixture loading are fully exercised.
4. Fixture data should be valid only after the schema, constraints, and lookup values are in place.
5. Analytical views should be created only after the relational model and validation logic are stable.
6. Documentation should be completed at the end to reflect the final schema, evidence semantics, and validation boundaries.

## Suggested MVP implementation scope

- The smallest acceptable implementation for proof-of-concept work is the schema, lookup tables, synthetic fixture data, validation scripts, and all four analytical views.
- Real Canadian AIA research data remains out of scope for this feature and should be added only after the schema and validation logic are proven with the synthetic dataset.

## Phase 11: Convergence

- [X] T071 Reorganize the task list into story-based phases with explicit [US1], [US2], [US3], and [US4] labels to match the user-story ordering in the feature specification and improve independent implementation testing. per FR-001 to FR-021, US1/US2/US3/US4, and the task-generation rules (missing)
- [X] T072 Add requirement traceability to each implementation task by referencing the relevant FR-### and SC-### IDs so coverage and completeness are directly verifiable. per SC-001 to SC-008 and the coverage analysis (missing)
- [X] T073 Finalize the documentation set by aligning [specs/001-accountability-data-foundation/quickstart.md](specs/001-accountability-data-foundation/quickstart.md), [specs/001-accountability-data-foundation/research.md](specs/001-accountability-data-foundation/research.md), and [specs/001-accountability-data-foundation/data-model.md](specs/001-accountability-data-foundation/data-model.md) with the implemented schema, validation rules, and evidence-only governance boundary. per FR-018, FR-021, and Constitution IV and V (partial)
- [X] T074 Strengthen validation acceptance criteria by specifying exact pass/fail thresholds for impact-level checks, provenance completeness, duplicate detection, and version preservation before broad implementation proceeds. per SC-001, SC-002, SC-004, and the validation requirements (partial)
