# Quickstart: Accountability Data Foundation

## Purpose

This quickstart describes the minimal operational workflow for the research database foundation. It is intentionally small and research-oriented: MySQL 8 is the system of record, SQL files define the schema and views, and a synthetic fixture dataset validates the design before real data is introduced.

## Prerequisites

- MySQL 8.x installed locally or in a development container
- A database client such as MySQL Workbench, mysql CLI, or a compatible SQL runner
- Git for version control
- Optional: Python 3.x for deterministic CSV export or validation support

## Local setup steps

1. Create a development database, for example:

```sql
CREATE DATABASE public_ai_accountability_observatory;
USE public_ai_accountability_observatory;
```

2. Load the SQL files in order from the version-controlled directory:

```text
specs/001-accountability-data-foundation/sql/schema/001_create_core_tables.sql
specs/001-accountability-data-foundation/sql/schema/002_reference_data.sql
specs/001-accountability-data-foundation/sql/schema/003_create_views.sql
```

3. Load validation SQL scripts:

```text
specs/001-accountability-data-foundation/sql/validation/001_check_integrity.sql
specs/001-accountability-data-foundation/sql/validation/002_check_allowed_values.sql
specs/001-accountability-data-foundation/sql/validation/003_check_provenance.sql
```

4. Load the synthetic fixture dataset used for testing design and view behavior:

```text
specs/001-accountability-data-foundation/sql/fixtures/synthetic_fixture_data.sql
```

5. Run validation queries to confirm:
   - referential integrity
   - impact-level constraints
   - allowed evidence-status values
   - allowed evidence-quality values
   - duplicate assessment detection
   - missing provenance detection
   - not-applicable handling

## Required analytical views

After schema creation, verify that the following views exist:

- `vw_system_accountability`
- `vw_high_impact_evidence_gaps`
- `vw_safeguards_by_impact_level`
- `vw_uncertain_or_missing_disclosures`

## Example validation checks

Use SQL checks similar to the following:

```sql
SELECT * FROM safeguard_evidence WHERE evidence_quality NOT IN (0, 1, 2);
SELECT * FROM safeguard_evidence WHERE evidence_status NOT IN ('documented', 'absent', 'not_disclosed', 'unclear', 'unknown', 'not_applicable');
SELECT assessment_id, COUNT(*)
FROM assessments
GROUP BY assessment_id, assessment_url
HAVING COUNT(*) > 1;
SELECT * FROM safeguard_evidence WHERE source_url IS NULL OR evidence_excerpt IS NULL;
```

## Manual verification workflow

Manual review is required before a record is treated as final evidence. Each coded observation should be checked for:

- the correct source assessment and version
- the exact section or page reference
- the relevant evidence excerpt
- a consistent evidence status
- a consistent evidence quality score
- an explicit uncertainty note if needed
- a clear applicability rationale where relevant

## Evidence status vs. evidence quality

The project keeps these fields separate:

- `evidence_status` tracks whether the safeguard is documented, absent, not disclosed, unclear, unknown, or not applicable.
- `evidence_quality` tracks the strength of the published evidence on the 0/1/2 rubric.
- `uncertainty_flag` is still separate from both; a record may be documented and weakly supported while also being ambiguous.

This distinction is important because non-disclosure is not the same as explicit absence, and a vague explanation is not the same as a concrete safeguard with review procedure details.

## Research dataset workflow

This MVP deliberately does not populate the real research dataset. The real AIA set should be added only after the schema and views are proven valid with the synthetic fixture data.

## Operational boundaries

This setup is not a deployed system and does not include:

- web UI
- API endpoints
- scraping jobs
- automation pipelines
- ML-based classification
- LLM labeling

The project remains a research-focused SQL foundation intended to support evidence-based investigation into published government assessment documentation.
