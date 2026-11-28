# Research Notes: Accountability Data Foundation

## Research objective

This feature is designed to answer one central question: do higher-impact Canadian government automated systems document stronger governance safeguards than lower-impact systems? The work is observational and documentation-based. It does not attempt to determine whether systems are ethically sound, legally compliant, or operationally safe in practice.

## Research design constraints

- The design is based on published Algorithmic Impact Assessments (AIAs) and related government documentation.
- The unit of analysis is the published document record and the coded safeguard evidence it contains.
- The project distinguishes between the system itself, the assessment object, the assessment version, and each safeguard observation.
- Missing disclosure is not treated as a proof of absence.
- Evidence quality and uncertainty are separate dimensions.
- Analysis is descriptive, comparative, and evidence-based, not predictive or compliance-driven.

## Decision logic

The research workflow should follow this logic:

1. Capture each assessment as a distinct record.
2. Preserve assessment version history.
3. Code each safeguard domain at the observation level.
4. Store the direct supporting evidence, not just a summary judgment.
5. Record the evidence status and evidence quality separately.
6. Separate uncertainty and applicability from whether a safeguard is documented.
7. Aggregate only at the view layer for research analysis.

## Why this design is needed

The project’s empirical question depends on trustworthy and reproducible observation. If the schema collapses values, overwrites versions, or treats non-disclosure as absence, the analysis will produce misleading results. This is why the design insists on provenance, explicit status categories, and versioned assessment data.

## Data quality principles

- Human verification is mandatory.
- Source evidence must be preserved.
- A safeguard can be documented but still weakly supported.
- A safeguard can be absent, unknown, or not applicable without being treated as a failure of evidence.
- The analysis must remain modest in scope and transparent about limitations.

## Evidence status vs. evidence quality

The research design separates the question of whether a safeguard is documented from the question of how well the published record supports it.

- `evidence_status` describes availability and disclosure conditions, such as documented, absent, not disclosed, unclear, unknown, or not applicable.
- `evidence_quality` measures the strength of the published support on a 0/1/2 rubric:
  - 0 = absent or not disclosed
  - 1 = claimed but insufficiently supported
  - 2 = described with concrete detail
- `uncertainty_flag` and `uncertainty_note` are retained as separate, reviewable metadata because ambiguous language is not the same as weak support.

This separation avoids collapsing silence, ambiguity, and explicit denial into one value and ensures the observatory evaluates documented evidence without inferring hidden compliance or underlying ethics.

## MVP scope

The MVP targets approximately 12-15 manually reviewed Canadian government AIAs. This is sufficient for exploratory analysis while remaining manageable for human verification. The real data corpus is intentionally excluded from this feature, and a synthetic fixture dataset is used for validation instead.

## Non-goals

This feature does not include:

- an application frontend
- an API layer
- machine learning classification
- automated compliance assessment
- real-time government data ingestion
- web scraping
- LLM-driven labeling
- visual analytics built into the database layer

## Expected analytical outputs

The design supports questions like:

- Which systems have higher published impact levels?
- Which high-impact systems have weak evidence of human oversight?
- Which systems do not clearly document appeal or recourse?
- Which domains have the most missing or uncertain information?
- Which assessments may be outdated?
- Does documented evidence become stronger as impact level increases?

All of these are framed as research questions about published documentation, not questions about real-world safety or legal compliance.
