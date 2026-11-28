# Data Model: Verified AIA Dataset

## Design Overview

The workflow has four data states and never edits one state into another in place:

1. **Raw sources**: original official files under `data/raw/aia_reports/`, immutable.
2. **Staging**: source inventory, extracted objective candidates, manual governance coding, and optional derived text under `data/staging/`; not eligible for database load.
3. **Verified research data**: a frozen, human-reviewed release under `data/verified/`.
4. **MySQL-ready/imported records**: validated rows mapped to Feature 001 plus the additive Feature 002 compatibility migration.

The initial files are 13 PDFs and one DOCX. File count, distinct assessment count, and assessment-version count are separate quantities.

## Identifiers and Relationships

- `source_id`: unique, non-null, persistent project identifier for every physical source file; assigned once and distinct from any official government identifier. Reuse it across manifest, staging, verified data, evidence coding, and MySQL import.
- `official_source_id`: nullable identifier assigned/published by the government; never substitutes for the internal `source_id`.
- `assessment_key`: stable project key for one distinct published assessment/version.
- `system_key`: stable project key for the assessed system across its assessment versions.
- `observation_key`: deterministic key for one `assessment_key` + `domain_code`.
- `excerpt_key`: key for one passage/location attached to an observation.
- `department_key`: stable source dataset key for the government department.

Relationship:

```text
Department 1 ── * System 1 ── * AssessmentVersion
SourceFile 1 ── * AssessmentVersionSource * ── 1 AssessmentVersion
AssessmentVersion 1 ── 8 GovernanceObservation
GovernanceObservation 1 ── * EvidenceExcerpt
```

Multiple physical files may refer to a single assessment version (for example a duplicate download or annex); only the designated authoritative assessment source is the primary assessment source. A new official revision receives a distinct `assessment_key` and links to the predecessor. An excluded source file remains in source inventory but has no included assessment row unless it documents an included assessment version.

## Entities and File Contracts

### Source Manifest (`source_manifest.csv`)

One row per raw file:

| Field | Meaning |
|---|---|
| `source_id` | Persistent project ID for this physical file. |
| `filename` | Original basename, unchanged. |
| `file_format` | Detected format (`pdf`, `docx`, `json`, or declared other). |
| `raw_sha256` | SHA-256 of exact raw bytes at inventory time. |
| `official_source_id` | Publisher's identifier, if printed/published; otherwise null with reason. |
| `official_source_id_unavailable_reason` | Required when no official identifier is published. |
| `department_name` | Responsible/issuing department where identified. |
| `assessment_title` | Published title where identified. |
| `official_url` | Official publication URL; null only with documented reason. |
| `official_url_unavailable_reason` | Required when no official URL is available. |
| `publication_date` | Source-published date, ISO `YYYY-MM-DD` or null. |
| `update_date` | Explicit source update date, ISO `YYYY-MM-DD` or null. |
| `version_label` | Published version label/date where available. |
| `disposition` | Staging may use `pending_review`; final values are `included`, `duplicate_file`, `supplement`, `summary`, `non_assessment`, or `excluded`. |
| `disposition_reason` | Required for non-`included` dispositions. |
| `duplicate_of_source_id` | Existing source record where this is a duplicate download. |
| `assessment_key` | Included assessment/version represented by this source, if any. |
| `notes` | Researcher notes; not a substitute for dedicated fields. |

### Assessment Metadata (`assessments.csv`)

One row per distinct `assessment_key`:

| Field | Meaning |
|---|---|
| `assessment_key` | Project identity for the published assessment/version. |
| `system_key` | Project identity shared across versions of the same system. |
| `department_key`, `department_name` | Responsible department identity and source label. |
| `system_name` | Published system name. |
| `assessment_title` | Published assessment title. |
| `system_purpose` | Human-verified account of the stated purpose. |
| `decision_context` | Human-verified decision automated or supported. |
| `affected_population` | Human-verified group affected. |
| `impact_level` | Published level, using Feature 001 codes or `unknown`. |
| `assessment_score` | Published numerical score, if available; do not infer from impact level. |
| `publication_date`, `update_date`, `version_label` | Separate dates/label as published, null when unavailable. |
| `supersedes_assessment_key` | Earlier version key, if source establishes lineage. |
| `personal_data_use` | Human-verified description or explicitly recorded missing state. |
| `human_involvement` | Human-verified description of human participation in the system's decision process. |
| `human_override_information` | Human-verified description of whether/how humans can override or change system output. |
| `metadata_reviewed_by`, `metadata_reviewed_at` | Human validation of extracted or transcribed metadata. |
| `metadata_verification_status` | `pending`, `verified`, or `needs_correction`. |
| `researcher_notes` | Context and interpretation notes. |

For each date field, store NULL when no date can be verified and record the reason in the corresponding metadata field-state record. If sources provide conflicting verifiable values for the same date field, use the most recent verifiable date as the canonical assessment value and preserve each conflicting claim with its source ID, exact location, excerpt, and resolution note. Publication and update dates remain separate fields; do not compare one field against the other to select a value.

Mechanical extraction may populate candidates in staging for filename/format, literal department/title/system labels, printed dates/version, impact level, and score. Purpose, decision context, affected population, and personal-data-use classification are never auto-finalized; human reviewers confirm source meaning.

### Metadata Field States (`metadata_field_states.csv`)

At least one row per required metadata field per assessment/version. Multiple rows for one field are allowed when sources make conflicting claims; each claim must preserve its own source, location, and excerpt so the canonical value can be reviewed without losing provenance. This makes disclosed values, non-disclosure, and unavailable evidence distinguishable without guessing from a blank cell:

| Field | Meaning |
|---|---|
| `assessment_key` | Parent assessment/version. |
| `field_name` | Canonical metadata field name from `assessment_metadata.csv`. |
| `information_status` | `documented`, `not_disclosed`, `unknown`, or `not_applicable`. |
| `source_id` | Source file reviewed for this field. |
| `source_location` | Exact page, question, section, paragraph, or equivalent locator when information is documented. |
| `source_excerpt` | Supporting text for documented values; blank for not disclosed. |
| `claimed_value` | Value stated by this source, retained separately for each claim including conflicts. |
| `notes` | Reason for unknown/not-applicable or details about conflicting source values. |

### Safeguard Observations (`safeguard_observations.csv`)

Exactly one row per `assessment_key` and `domain_code` (eight rows for each included assessment/version):

| Field | Meaning |
|---|---|
| `observation_key` | Stable project key for the assessment/domain pair. |
| `source_id` | Primary source file supporting the assessment. |
| `assessment_key` | Assessment/version to which the coding applies. |
| `domain_code` | One of the eight canonical domain codes below. |
| `evidence_status` | One of six canonical Feature 001 tokens. |
| `evidence_quality` | Nullable integer: 0, 1, or 2; NULL for unclear, unknown, and not applicable. |
| `uncertainty_flag` | Boolean independent of status/quality. |
| `uncertainty_note` | Required when uncertainty is flagged. |
| `is_applicable` | False exactly when status is `not_applicable`. |
| `applicability_note` | Required rationale for non-applicability. |
| `reviewed_scope` | Pages/sections/questions searched; required for `not_disclosed`. |
| `researcher_notes` | Rationale and interpretation, including conflicts. |
| `verification_status` | `pending`, `verified`, or `needs_revision`. |
| `reviewed_by`, `reviewed_at` | Human reviewer and timestamp. |

Canonical domains:

| `domain_code` | Display name |
|---|---|
| `human_oversight` | Human oversight |
| `explanation` | Explanation |
| `appeal_or_recourse` | Appeal / recourse |
| `bias_or_performance_testing` | Bias and performance testing |
| `monitoring` | Monitoring |
| `privacy_or_data_governance` | Privacy / data governance |
| `consultation` | Consultation |
| `peer_review` | Peer review |

### Evidence Excerpts (`evidence_excerpts.csv`)

Zero or more rows per observation; each text excerpt is separately reviewable:

| Field | Meaning |
|---|---|
| `excerpt_key` | Stable key for the cited passage. |
| `observation_key` | Parent domain observation. |
| `source_id` | Exact physical file containing the passage. |
| `source_url` | Official source URL, or null when unavailable. |
| `source_url_unavailable_reason` | Required when `source_url` is null. |
| `source_location` | Precise page, question, section, paragraph, table, or equivalent locator. |
| `evidence_excerpt` | Exact source text, preserving relevant wording. |
| `excerpt_context` | Short context needed to interpret the quotation. |

For `documented`, `absent`, and `unclear` observations, retain source text and locator for each passage used to support the judgment. For `not_disclosed`, do not create a fabricated excerpt; store the reviewed scope on the observation and retain the source URL. For `unknown`, record the unavailable/uninterpretable reason; add excerpts only if there is relevant text. `not_applicable` requires an applicability rationale and source support where the report provides it.

## Evidence Status and Quality Rules

Status, quality, uncertainty, and applicability are separate values:

| Status | Meaning | Quality rule |
|---|---|---|
| `documented` | Report describes a safeguard or measure. | Normally 1 if mentioned without sufficient supporting detail; 2 if concrete supporting detail is present. |
| `absent` | Report explicitly says safeguard is not present/available. | 0; cite the explicit negative statement. |
| `not_disclosed` | Safeguard was not found in reviewed report scope. | 0; record URL and reviewed scope, not an invented excerpt. |
| `unclear` | Relevant text is ambiguous or incomplete. | NULL and `uncertainty_flag=true`; explain the uncertainty. |
| `unknown` | Source/status cannot be determined because the source is missing, inaccessible, incomplete, or uninterpretable. | NULL and `uncertainty_flag=true`; explain the uncertainty. Never treat as absent or score zero. |
| `not_applicable` | The safeguard does not apply to the system context. | NULL, `is_applicable=false`, and an applicability rationale. |

`uncertainty_flag` describes interpretive or source uncertainty, not missing quality. For quality statistics, include only numeric scores on applicable observations; neither NULL quality nor inapplicable observations may be converted to zero. A score of 2 does not certify real-world effectiveness, ethics, safety, or legal compliance.

## Verification Lifecycle

```text
staged -> pending_review -> verified
                      \-> needs_revision -> pending_review
```

- Only a human reviewer may move an observation to `verified`.
- Verification requires the original source/version, status, quality, uncertainty, applicability, excerpts or reviewed scope, and notes to be checked.
- Metadata verification is tracked separately from governance-observation verification.
- An assessment version is eligible for the verified release only when its required metadata is verified and all eight domain observations are verified.
- The entire release must pass structural, provenance, uniqueness, allowed-value, independent sample review, researcher self-review, and MySQL compatibility validation before import preparation.
- Researcher self-review is recorded in staging `self_review.json`; SC-006 independent sample-review rows are retained in `independent_review.csv` in each immutable release.
- Corrections create a new verified release; prior release files remain available for reproducibility.

## Feature 001 Mapping and Additive Compatibility

Base mappings:

| Verified entity | Feature 001 table/columns |
|---|---|
| Department | `departments.department_name`, `department_short_name`, `department_url` |
| System | `ai_systems.system_name`, `system_description`, `system_type`, `department_id` |
| Assessment/version | `assessments.assessment_title`, `assessment_url`, `publication_date`, version fields, `impact_level`, `supersedes_assessment_id`; primary source location/excerpt maps to existing evidence columns where possible. |
| Domain | `safeguard_domains.domain_code`, `domain_name`, `domain_definition`, `sort_order` |
| Observation | `safeguard_evidence.assessment_id`, `domain_id`, `evidence_status`, `evidence_quality`, uncertainty/applicability fields, review fields; the primary citation maps to existing source columns. |

The base schema does not store raw source identity/hash/disposition, assessment score or update date, structured per-assessment purpose/decision/population/personal-data/human-involvement facts, per-field metadata disclosure states and citations, multiple citations per observation, or explicit verification state. It has no uniqueness constraint for assessment/domain and requires evidence quality to be non-null. Add a minimal additive migration with a source-file registry and assessment/source relationship; an assessment-context table; per-field metadata provenance; an evidence-excerpt child table; an import-release record; nullable `evidence_quality`; and a unique assessment/domain key after duplicate review. Do not overload notes or descriptions for structured facts. Revise Feature 001 provenance validation so non-disclosure records cite URL and reviewed scope without requiring a quotation.

Do not fabricate department, system, assessment title, or URL values to satisfy existing `NOT NULL` columns. If any included record cannot satisfy those database constraints from verified sources, the import gate must reject it and report the exact incompatibility; revise the additive migration only when source review confirms a necessary, scoped representation. Add a verification-state column for imported governance rows; the imported release record and reviewer attribution must agree that only verified observations were loaded.

`not_applicable` maps to the explicit status, NULL quality, and `is_applicable=false`. `unclear` and `unknown` map to NULL quality and `uncertainty_flag=true`. Never coalesce NULL or non-applicable observations to zero. Feature 002 does not change aggregate queries or perform statistical analysis.

## Validation Invariants

1. Every raw source has exactly one manifest row and matching raw hash.
2. Every included assessment/version refers to at least one source file and has a stable assessment key.
3. Every required metadata field per assessment/version has a field-state row; documented values have source location/excerpt, and missing states have an explanation where required.
4. No source ID or assessment key is blank or reused; duplicate files are not separate assessments.
5. Each included assessment/version has exactly eight observations, one per canonical domain.
6. No observation duplicates its assessment/domain pair.
7. Every observation has an allowed status, quality in `{0,1,2,NULL}`, and valid applicability/uncertainty fields.
8. `absent` and `not_disclosed` require quality 0; `unclear`, `unknown`, and `not_applicable` require NULL; documented normally requires quality 1 or 2.
9. `unclear` and `unknown` require `uncertainty_flag=true` and an explanatory note.
10. `not_applicable` iff `is_applicable=false`; quality NULL; rationale present.
11. `absent` requires a cited explicit negative source excerpt.
12. `not_disclosed` requires source URL and reviewed scope; it has no fabricated excerpt.
13. `documented` observations require at least one cited excerpt with exact location.
14. Only human-verified metadata and observations enter a frozen verified release.
15. All version predecessor links resolve and do not form cycles; only one current version per system.
16. All import keys map to existing or migrated references; each import includes only a verified, validated release and runs transactionally.
17. Every source row has a unique, non-null internal `source_id`; the nullable official identifier never replaces it.
18. The verified source manifest contains no `pending_review` disposition; duplicate-file rows resolve to an existing source ID.
19. For each publication/update date field, no verifiable source date means canonical NULL with a recorded reason; conflicting verifiable claims resolve to the most recent date while preserving all claims and provenance.
