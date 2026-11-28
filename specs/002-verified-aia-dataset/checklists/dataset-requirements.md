# Requirements Quality Checklist: Verified AIA Dataset

**Purpose**: Review whether Feature 002's specification and plan define a complete, clear, and consistent research-data workflow before implementation
**Created**: 2026-11-29
**Feature**: [spec.md](../spec.md) and [plan.md](../plan.md)

**Review Ownership**: This checklist is a reviewer-owned requirements-quality review artifact. Mark an item `[x]` only when the reviewer determines the requirements-quality criterion is satisfied.
**Marker Semantics**: `[x]` means the criterion has been reviewed and satisfied for requirements quality. It does not mean implementation work is complete.

## Requirement Completeness

- [ ] CHK001 Are raw-source immutability requirements explicit for inventory, extraction, staging, verification, and import steps? [Completeness, Spec §FR-002, Plan §Constraints]
- [ ] CHK002 Do the specification and plan consistently require a stable project `source_id` for every physical source file, separate from any official government identifier? [Conflict, Spec §FR-019, Plan §1]
- [ ] CHK003 Are all required source-manifest fields specified, including source identity, filename, department, assessment title, official URL, format, publication/update dates, version, and notes? [Completeness, Spec §FR-019, Plan §1]
- [ ] CHK004 Does the source-manifest requirement define how unavailable official URLs, official identifiers, dates, and version labels are represented without fabricated values? [Completeness, Spec §FR-004, Plan §1]
- [ ] CHK005 Are source-file identity and distinct assessment/version identity separately defined, including how one version may relate to duplicate downloads, supplements, summaries, or multiple files? [Completeness, Spec §FR-001, Plan §2]
- [ ] CHK006 Are all required assessment and system metadata fields represented, including purpose, decision context, affected population, personal-data use, human involvement, and human override? [Completeness, Spec §FR-004–FR-005, Plan §2]
- [ ] CHK007 Are source formats and the treatment of extracted or converted text defined for PDF, JSON, DOCX, and other official formats without altering the originals? [Completeness, Spec §FR-018, Plan §3]
- [ ] CHK008 Are the boundaries between raw sources, unverified staging, verified research data, and MySQL-ready/imported records explicitly defined? [Completeness, Spec §FR-017, Plan §Project Structure, Data Model §Design Overview]

## Requirement Clarity

- [ ] CHK009 Does the coding specification define all six status values—documented, absent, not disclosed, unclear, unknown, and not applicable—with mutually distinguishable meanings? [Clarity, Spec §FR-006–FR-007, Data Model §Evidence Status and Quality Rules]
- [ ] CHK010 Is the evidence-quality rubric stated consistently as 0 = absent or not disclosed, 1 = mentioned without sufficient supporting detail, and 2 = supported by concrete information? [Conflict, Spec §FR-008, Data Model §Evidence Status and Quality Rules]
- [ ] CHK011 Are the allowed status/quality combinations for unclear and unknown observations explicit and consistent between the specification and plan? [Ambiguity, Spec §FR-007–FR-009, Data Model §Evidence Status and Quality Rules]
- [ ] CHK012 Are uncertainty, evidence status, evidence quality, and applicability defined as separate dimensions, including when an uncertainty note or applicability rationale is required? [Clarity, Spec §FR-008–FR-009, Data Model §Evidence Status and Quality Rules]
- [ ] CHK013 Is not-applicable handling explicit about NULL quality, the applicability flag, rationale, and exclusion from later evidence-quality statistics? [Completeness, Spec §FR-008, Data Model §Feature 001 Mapping]
- [ ] CHK014 Does the evidence rule clearly prohibit treating missing public disclosure as proof that a safeguard does not exist? [Clarity, Spec §FR-007, FR-010]
- [ ] CHK015 Are objective metadata extraction and human-coded judgments distinguished field by field, including which extracted values require human confirmation? [Clarity, Spec §FR-012, Plan §4]
- [ ] CHK016 Is the prohibition on automated assignment of governance meaning, evidence quality, meaningful oversight, applicability, and compliance judgments explicit and consistent across the spec and plan? [Consistency, Spec §FR-011–FR-012, Plan §Constraints]

## Requirement Consistency

- [ ] CHK017 Are requirements consistent about whether a project-assigned stable `source_id` is mandatory when an official source ID is absent? [Conflict, Spec §Clarifications, Spec §FR-019, Plan §1]
- [ ] CHK018 Are NULL quality for unclear/unknown/not-applicable observations and quality 0 for absent/not-disclosed observations consistently required across artifacts? [Consistency, Spec §FR-008, Data Model §Evidence Status and Quality Rules]
- [ ] CHK019 Do the specification, plan, and Feature 001 mapping agree on whether a not-disclosed observation retains its official source URL and reviewed scope without requiring a fabricated excerpt? [Consistency, Spec §FR-013, Plan §Import and Validation, Data Model §Validation Invariants]
- [ ] CHK020 Are exactly one observation per assessment-version/domain and retention of multiple separately cited excerpts consistently required? [Consistency, Spec §FR-020, Data Model §Safeguard Observations]
- [ ] CHK021 Are duplicate downloads, repeated assessments, revised versions, and multiple versions of one system distinguished consistently, with no silent merge or overwrite? [Consistency, Spec §FR-001, FR-003, FR-014, Plan §2]
- [ ] CHK022 Are MySQL compatibility requirements consistent with Feature 001's actual fields and the plan's proposed additive migration, without relying on notes or fabricated required values? [Consistency, Spec §FR-015, Plan §Feature 001 Compatibility Findings]

## Acceptance Criteria Quality

- [ ] CHK023 Do the success criteria require complete source disposition, required metadata states, and source provenance for every included assessment/version? [Acceptance Criteria, Spec §SC-001–SC-002]
- [ ] CHK024 Do the success criteria define objectively measurable human-verification and provenance coverage for every substantive observation? [Measurability, Spec §SC-003–SC-006]
- [ ] CHK025 Does the plan define a fail-closed promotion/import gate that rejects unverified records and does not silently omit defective assessment versions? [Acceptance Criteria, Plan §Import and Validation, Quickstart §5–7]
- [ ] CHK026 Does a measurable success criterion require that only a human-verified and validated release is imported, with that release loaded transactionally? [Acceptance Criteria, Spec §SC-012, Plan §Testing, Data Model §Validation Invariants]

## Scenario and Edge-Case Coverage

- [ ] CHK027 Are unreadable, incomplete, or inaccessible sources distinguished from reports that simply do not disclose a safeguard? [Coverage, Spec §Edge Cases, Data Model §Evidence Status and Quality Rules]
- [ ] CHK028 Do requirements specify exact source locations and supporting excerpts for coded evidence, and a reviewed source scope instead of a fabricated excerpt for non-disclosure? [Completeness, Spec §FR-013, Data Model §Evidence Excerpts]
- [ ] CHK029 Are rules defined for multiple or conflicting excerpts in the same domain, including how all cited passages support one domain-level judgment? [Coverage, Spec §FR-020, Data Model §Evidence Excerpts]
- [ ] CHK030 Are duplicate observation detection and one-observation-per-domain cardinality requirements explicit for both staging validation and MySQL uniqueness? [Completeness, Spec §FR-020, Data Model §Validation Invariants]
- [ ] CHK031 Are missing dates kept NULL when none can be verified, and are conflicting verifiable claims for the same date field resolved to the most recent date while preserving each claim's provenance? [Coverage, Spec §FR-014, Data Model §Assessment Metadata]

## Dependencies, Scope, and Reproducibility

- [ ] CHK032 Does the plan identify all required mappings or additive schema changes for source identity, assessment context, field-level metadata provenance, multiple excerpts, verification state, and import release provenance? [Completeness, Spec §FR-015, Plan §Feature 001 Compatibility Findings]
- [ ] CHK033 Is there an explicit requirement that no staging or unverified record can be imported, even if it passes structural validation? [Clarity, Spec §FR-011, Plan §Import and Validation]
- [ ] CHK034 Are reproducibility materials specified for source selection, extraction method/version, coding definitions, human review, validation outputs, and exact imported release? [Completeness, Spec §FR-016, FR-022, Plan §Researcher Workflow]
- [ ] CHK035 Are all planned validation categories explicit, including source IDs, provenance, allowed statuses/quality, non-applicability, duplicates, verification state, excerpts, and version consistency? [Completeness, Plan §Import and Validation, Data Model §Validation Invariants]
- [ ] CHK036 Are scraping, statistical analysis, prevalence claims, compliance judgments, Power BI, ML, and LLM classification explicitly outside scope while verified-only import remains permitted? [Scope, Spec §FR-017, Plan §Constraints]
- [ ] CHK037 Are remaining implementation choices separated from resolved research requirements and documented as deferred decisions where appropriate? [Clarity, Research §Deferred to Implementation]

## Notes

- Mark items `[x]` only after review confirms the requirements-quality criterion is satisfied.
- Leave items unchecked when they still require clarification, correction, or reviewer evaluation.
- This checklist assesses the specification and plan, not implementation completion.
- `/speckit-implement` reads checklist state as a gate and must not modify markers.
- The separate `requirements.md` checklist is maintained by `/speckit-specify` and `/speckit-clarify`.
- Add findings inline and link to relevant specification or planning sections.
