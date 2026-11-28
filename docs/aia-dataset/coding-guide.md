# Governance Evidence Coding Guide

## Scope and responsibility

Code what the published AIA supports, not whether a safeguard exists in practice, is effective, or complies with law. A human researcher assigns domain meaning, evidence status, quality, uncertainty, and applicability. Extraction may present literal source text but must not make these judgments.

For each included assessment version, create exactly one observation for each canonical domain. Retain every relevant quotation as a separately identified excerpt/location attached to that observation.

## Domains

| Code | Domain | Include |
|---|---|---|
| `human_oversight` | Human oversight | Human review, intervention, approval, or authority |
| `explanation` | Explanation | Reasons or process information for operators or affected people |
| `appeal_or_recourse` | Appeal / recourse | Complaint, challenge, reconsideration, correction, or redress |
| `bias_or_performance_testing` | Bias and performance testing | Fairness, discrimination, accuracy, or performance tests |
| `monitoring` | Monitoring | Post-deployment review, audit, or performance tracking |
| `privacy_or_data_governance` | Privacy / data governance | Personal data, access, retention, security, and data management |
| `consultation` | Consultation | Stakeholder, public, or affected-community input |
| `peer_review` | Peer review | Independent expert review or challenge |

## Evidence status

- `documented`: relevant safeguard information is described.
- `absent`: the report explicitly says the safeguard is absent or unavailable.
- `not_disclosed`: the safeguard was not found in the report areas reviewed. Record the review scope; silence is not proof of real-world absence.
- `unclear`: relevant text is ambiguous or insufficient to determine the status.
- `unknown`: the source or information is unavailable or uninterpretable.
- `not_applicable`: the safeguard does not apply to the assessed context; explain why.

## Evidence quality

Quality is separate from status, uncertainty, and applicability.

- `0`: only for `absent` or `not_disclosed`.
- `1`: safeguard is mentioned but lacks enough concrete supporting detail.
- `2`: safeguard is supported with concrete information.
- `NULL`: required for `unclear`, `unknown`, and `not_applicable`.

Documented observations normally use 1 or 2. Unclear/unknown require `uncertainty_flag=true` and an explanatory note. Not-applicable requires `is_applicable=false`, NULL quality, and a rationale. Never use 0 for unclear, unknown, or not applicable. Do not treat NULL or inapplicable observations as zero-valued quality evidence.

## Excerpts and verification

Retain exact supporting text and its source file and precise page/question/section/paragraph locator. Multiple passages produce multiple excerpt rows for one observation. For non-disclosure, do not fabricate a quotation; identify the source URL (or why unavailable) and reviewed scope. If any other status has no excerpt, explain why in researcher notes.

The original report remains the source of truth. A human verifies extracted metadata and every substantive governance observation against that report before marking the record verified. Record reviewer attribution and timestamp. Automated tools must not determine governance meaning or quality.
