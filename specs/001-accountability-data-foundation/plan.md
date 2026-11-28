# Implementation Plan: Accountability Data Foundation

**Branch**: `001-accountability-data-foundation` | **Date**: 2026-08-15 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `/specs/001-accountability-data-foundation/spec.md`

## Summary

This feature establishes the research data foundation for evaluating whether higher-impact Canadian government automated systems document stronger governance safeguards. The project is intentionally small, evidence-first, and documentation-oriented: MySQL 8 is the authoritative relational store, Python is limited to deterministic validation and export tasks, and the observatory’s core analytic work is carried out through version-controlled SQL schema, reference data, and analytical views.

The design prioritizes a clear separation between the underlying AI system, the published assessment record, assessment versioning, and each coded safeguard observation. It preserves provenance for every substantive coded finding, distinguishes evidence status from evidence quality, and keeps uncertainty separate from the support level of the published documentation.

## Technical Context

**Language/Version**: SQL for database design; Python 3.x only for validation and export tasks; no production application code in MVP

**Primary Dependencies**: MySQL 8, Python standard library or pandas only for deterministic validation and analysis support

**Storage**: MySQL 8 relational database, with version-controlled SQL files for schema, reference data, validation, and views

**Testing**: SQL-based validation scripts, fixture load tests, schema checks, and manual review of evidence provenance

**Target Platform**: Local development environment; research-focused database-backed workflow, not a deployed service

**Project Type**: Research database / analytical foundation

**Performance Goals**: Support a small MVP dataset of roughly 12-15 manually reviewed assessments and their safeguard observations without introducing unnecessary infrastructure complexity

**Constraints**: Keep the system intentionally narrow; no web app, no API, no ML, no scraper, no live government integrations, no LLM classification, and no automated legal-compliance decisions

**Scale/Scope**: Small observational research database for Canadian government AIAs; designed for manual verification and reproducible analysis rather than production-scale operational use

## Constitution Check

This plan must satisfy the constitution’s governing constraints:

- Research question first: the design exists to answer whether higher-impact systems document stronger safeguards.
- MySQL as central structured data layer: all primary entities and analytical outputs are relational and version-controlled in SQL.
- Python/Pandas support only where useful: validation, CSV import/export, or later analysis support; Python does not replace the relational database.
- Power BI as final exploratory visualization: the schema and views are designed to support a downstream Power BI layer, not to embed visualization logic in the database.
- Evidence traceability mandatory: every coded observation stores its assessment identity, version, source URL, location, evidence excerpt, and researcher notes.
- Published documentation only: the model is designed to encode what is disclosed in government AIAs, not to infer hidden ethics or legal compliance.
- Distinct status categories required: documented, absent, not disclosed, unclear, unknown, and not applicable remain separate fields or coded concepts.
- Evidence quality rubric enforced: quality values remain 0, 1, or 2 under the constitution’s rubric.
- Fairness/privacy/autonomy/contestability/responsibility remain separate analytical dimensions, not a single score.
- Statistical humility: the design acknowledges small-sample observational limits and avoids over-claiming.
- Human verification mandatory: the plan includes manual validation and evidence review as part of the MVP workflow.
- No unnecessary technologies: the design explicitly excludes ML, LLMs, scraping, Streamlit, n8n, and live API integrations.
- Policy recommendations grounded in evidence: the schema and views support empirical findings, not speculative governance policy assertions.
- Reproducibility mandatory: schema, reference data, validation checks, and analytical views are stored in version-controlled SQL files.

## Project Structure

### Documentation (this feature)

```text
specs/001-accountability-data-foundation/
├── spec.md          # Feature specification
├── plan.md          # Implementation plan
├── research.md      # Research and design rationale
├── data-model.md    # Relational model and constraints
├── quickstart.md    # Database setup and validation steps
├── sql/
│   ├── schema/
│   │   ├── 001_create_core_tables.sql
│   │   ├── 002_reference_data.sql
│   │   └── 003_create_views.sql
│   ├── validation/
│   │   ├── 001_check_integrity.sql
│   │   ├── 002_check_allowed_values.sql
│   │   └── 003_check_provenance.sql
│   └── fixtures/
│       └── synthetic_fixture_data.sql
├── python/
│   ├── validate_imports.py
│   ├── export_csv.py
│   └── statistical_checks.py
└── tests/
    └── sql/
        └── fixture_validation.sql
```

### Database and research artifact structure

```text
database/
├── mysql/
│   ├── init/
│   └── schema/
└── scripts/
```

**Structure Decision**: The feature will use a small, repository-local SQL-first architecture. MySQL 8 remains the system of record, while Python is restricted to deterministic validation and export tasks used during research preparation. The repository will keep all core schema and query logic in version-controlled SQL rather than hidden in application code.

## Phase Breakdown

### Phase 0 — Research and constraints

- Confirm the research question, data entities, and analytical needs from the feature specification.
- Validate that the design remains documentation-only and does not infer real-world legal or ethical compliance.
- Confirm the MVP scope: approximately 12-15 manually verified Canadian government AIAs, plus synthetic fixtures for database testing.

### Phase 1 — Relational data model

- Finalize the minimum relational model for departments, AI systems, assessments, safeguard domains, and safeguard evidence.
- Define versioning strategy for assessment rows and provenance requirements.
- Define evidence status, evidence quality, uncertainty, and applicability rules.
- Document constraints and reference data.

### Phase 2 — SQL implementation and validation

- Create schema and constraints in version-controlled SQL files.
- Add views for the required analytical outputs.
- Build validation SQL for referential integrity, status values, quality values, provenance completeness, and duplicate detection.
- Add fixture data to validate design behavior in a controlled, synthetic sample.

### Phase 3 — Research readiness and manual verification

- Use the synthetic fixture dataset to validate SQL queries and view outputs.
- Perform manual spot checks on evidence excerpt retention and status distinctions.
- Confirm the design is ready to accept real AIAs without changing the schema for project-specific code logic.

## Data Model Design

The model should preserve a strict distinction between the system record, assessment record, and evidence observation. The minimal schema is expected to include the following core tables:

### 1. departments

Purpose: represent Canadian departments or agencies.

Key fields:
- department_id (PK)
- department_name
- department_short_name
- department_url (optional)
- created_at

Relationships:
- one-to-many with ai_systems
- one-to-many with assessments when department ownership is directly attached to the assessment record

### 2. ai_systems

Purpose: represent the underlying automated or AI-supported system.

Key fields:
- system_id (PK)
- department_id (FK to departments)
- system_name
- system_description
- system_type
- is_ai_supported
- created_at

Relationships:
- one-to-many with assessments
- one-to-many with evidence records if analysis is system-centered rather than assessment-centered

### 3. assessments

Purpose: represent each published Algorithmic Impact Assessment record and its version-specific metadata.

Key fields:
- assessment_id (PK)
- system_id (FK to ai_systems)
- department_id (FK to departments, optional if department is recorded on assessment separately)
- assessment_title
- assessment_url
- source_url
- publication_date
- version_label or version_number
- version_date
- is_current_version
- supersedes_assessment_id (nullable FK to assessments)
- status_flag
- created_at

Critical design decisions:
- Each assessment version is a distinct row.
- Older versions remain in the database and are not overwritten.
- `is_current_version` identifies the latest accepted version, while historical versions remain fully queryable.
- The system should support duplicate and supersession detection without silently merging records.

### 4. safeguard_domains

Purpose: define the domain categories used to structure coding decisions.

Key fields:
- domain_id (PK)
- domain_name
- domain_code
- domain_definition
- sort_order

Examples:
- human_oversight
- explanation
- appeal_or_recourse
- bias_or_performance_testing
- monitoring
- privacy_or_data_governance
- consultation
- peer_review

### 5. safeguard_evidence

Purpose: record each coded observation about a safeguard within a given assessment.

Key fields:
- evidence_id (PK)
- assessment_id (FK to assessments)
- domain_id (FK to safeguard_domains)
- evidence_status
- evidence_quality
- uncertainty_flag
- uncertainty_note
- is_applicable
- applicability_note
- evidence_excerpt
- source_page_or_section
- source_url
- researcher_notes
- reviewed_by
- reviewed_at
- created_at
- updated_at

Critical design decisions:
- `evidence_status` stores documented, absent, not disclosed, unclear, unknown, or not applicable as distinct concepts.
- `evidence_quality` is a separate field using the constitution’s 0/1/2 rubric.
- `uncertainty_flag` and `uncertainty_note` are separate from evidence quality.
- `source_url`, `source_page_or_section`, and `evidence_excerpt` preserve the source provenance required for traceability.
- One record represents one coded safeguard observation for one domain in one assessment; multiple observations should be kept distinct rather than collapsed into summary values.

## Database Architecture

The architecture will be intentionally simple and research-friendly:

1. MySQL 8 holds the authoritative dataset and all classification tables.
2. SQL schema files define the table structure, constraints, indices, and reference data.
3. SQL validation scripts enforce integrity rules, allowed values, and missing-provenance checks.
4. Analytical views materialize the research queries needed for exploratory reporting.
5. Power BI can consume these views without modifying the database’s evidentiary records.

### Required analytical views

The database must include the following analytical views:

- `vw_system_accountability`
  - aggregates each system’s assessment records, impact level, and data quality summary
- `vw_high_impact_evidence_gaps`
  - highlights high-impact systems with weak or missing evidence in key safeguard domains
- `vw_safeguards_by_impact_level`
  - compares safeguard documentation and evidence quality by impact level
- `vw_uncertain_or_missing_disclosures`
  - surfaces unclear, unknown, missing, or not-disclosed elements across the corpus

These views should be defined in SQL and remain deterministic and reproducible.

## Validation Approach

Validation is centered on database integrity and evidence quality discipline.

### Required validation checks

- Referential integrity across departments, systems, assessments, domains, and evidence observations
- Allowed impact levels enforced through lookup tables or constrained reference values
- Allowed evidence status values: documented, absent, not disclosed, unclear, unknown, not applicable
- Allowed evidence-quality values: 0, 1, 2 only
- Duplicate assessment detection, including near-duplicate publication records and duplicate assessment URLs
- Missing provenance checks for source URL, source location, evidence excerpt, and version labeling
- Not-applicable safeguard checks to ensure the field is stored distinctly from absence and non-disclosure
- Human-review flags that preserve the distinction between coded observation and verified assessment evidence

### Validation philosophy

The validation logic must be deterministic and transparent. No fuzzy classification, LLM-based abstracts, or inference engine will determine the evidence state; human review remains necessary before a record is accepted as final.

## SQL File Organization and Version Control

All database logic will be version-controlled in SQL files and loaded in a deterministic order.

### Suggested SQL order

1. `001_create_core_tables.sql` — create departments, ai_systems, assessments, safeguard_domains, safeguard_evidence
2. `002_reference_data.sql` — insert impact levels, evidence-status lookup values, domain definitions, and valid evidence-quality values
3. `003_create_views.sql` — create the required analytical views
4. `004_validation_checks.sql` — create validation queries or stored checks
5. `005_fixture_data.sql` — insert a small synthetic dataset for design verification

This order ensures the schema and reference data are available before analytical views are generated and before fixture tests are run.

## Fixture Data Strategy

The MVP will not populate the real research dataset. Instead, it will include a small synthetic fixture dataset constructed to test the following scenarios:

- a system with multiple assessment versions
- a system with evidence quality 0, 1, and 2 across different safeguard domains
- a safeguard recorded as not applicable
- an unclear or unknown safeguard status
- a duplicate publication record that should be flagged rather than merged silently
- a high-impact system with weak evidence for human oversight
- a lower-impact system with stronger support for privacy or monitoring

The synthetic dataset exists only to validate schema design and query output, not to represent a final research corpus.

## Quickstart and Testing Approach

### Repository setup

1. Create a local MySQL 8 instance.
2. Create a development database named for the project, such as `public_ai_accountability_observatory`.
3. Run the SQL files in the version-controlled order described above.
4. Load the fixture dataset for testing.
5. Query the analytical views to validate outputs.

### Validation workflow

1. Run integrity checks against the schema.
2. Run value checks for status fields and evidence-quality field constraints.
3. Validate provenance completeness for assessment and evidence records.
4. Confirm version-specific assessment rows remain separate from current records.
5. Review synthetic query outputs for the required views.
6. Manual verification of evidence excerpts and notes before final acceptance.

### Python usage

Python remains optional and limited to deterministic tasks, including:

- CSV export of view outputs for review
- validation scripts for import/export consistency
- later statistical analysis on cleaned relational data

Python must not be the source of truth for evidence coding, provenance retention, or compliance assessment.

## Risks and Mitigations

### Risk: Collapsing uncertainty into quality or absence
Mitigation: maintain separate fields for evidence status, evidence quality, uncertainty, and applicability.

### Risk: Overwriting versions of the same assessment
Mitigation: use a versioned assessment table with `supersedes_assessment_id` and `is_current_version`.

### Risk: Misinterpreting missing disclosure as no safeguard
Mitigation: differentiate `not disclosed` from `absent`, `unknown`, and `not applicable` in both schema and analytics.

### Risk: Letting the database become operational rather than research-oriented
Mitigation: keep the design small, manual, and evidence-first; no API or app layer in this MVP.

## Success Criteria for the Plan

- The project clearly separates system identity from assessment records and evidence observations.
- Assessment versions are retained and queryable without overwriting.
- Evidence status, evidence quality, and uncertainty remain distinct.
- The schema supports the required analytical views and research questions.
- Synthetic fixtures test the design without introducing the full research dataset.
- The design remains within the constitution’s constraints and avoids unnecessary implementation complexity.

## Next Step

The next step is to generate the dependency-ordered task breakdown for this plan, using the Spec Kit task workflow. The implementation remains intentionally small and research-oriented, with manual validation and SQL-first evidence handling as the core operating model.
