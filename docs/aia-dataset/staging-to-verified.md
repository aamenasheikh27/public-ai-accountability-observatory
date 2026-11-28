# Staging-to-Verified Workflow

`data/staging/` contains source-linked working files and optional extracted text. The source manifest is one row per physical raw file. `assessments.csv` holds one candidate record per assessment version; metadata field states preserve disclosure status and date/source claims. `safeguard_observations.csv` holds exactly one row per version/domain, and `evidence_excerpts.csv` holds each cited passage separately.

Validation checks schema values, references, raw hashes, duplicates, version lineage, date resolution, excerpt provenance, status/quality rules, applicability, and all eight canonical domains. A passing staging validation is not human verification and does not make a row importable.

Promotion additionally requires all source dispositions to be final, metadata and observations manually verified, a completed researcher self-review, and the SC-006 second-researcher review. A failed gate returns actionable errors and creates no release. Successful promotion writes a new release directory under `data/verified/releases/` with input/output hashes and validation results. Releases are immutable.
