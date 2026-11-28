# Feature Specification: Verified AIA Dataset

**Feature Branch**: `002-verified-aia-dataset`

**Created**: 2026-11-28

**Status**: Draft

**Input**: User description: "Create a reproducible, manually verified research dataset from the locally collected official Canadian government Algorithmic Impact Assessment reports, preserving traceability and compatibility with the Accountability Data Foundation."

## Clarification Decisions

Resolved clarification decisions are incorporated into the normative functional requirements and success criteria below; this section intentionally avoids repeating them.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Review a complete, curated assessment record (Priority: P1)

A researcher needs a structured record for each included assessment so that the responsible department, system, purpose, decision context, affected population, impact information, dates, version, data use, and governance practices can be reviewed together without inventing information absent from the source.

**Why this priority**: Complete assessment-level context is necessary before any later comparison or import can be trusted.

**Independent Test**: Review each source document's recorded disposition and each included assessment record against its original publication. Verify that required information is present when disclosed and is explicitly identified as unavailable or undisclosed otherwise.

**Acceptance Scenarios**:

1. **Given** a source document in the collected AIA corpus, **When** it is reviewed for inclusion, **Then** the dataset records whether it represents a distinct official assessment/version or why it was excluded or treated as a duplicate.
2. **Given** an included assessment, **When** a researcher reviews its metadata, **Then** the record identifies the department, system name, assessment title, purpose, decision context, affected population, impact level, assessment score where available, publication/update information, and version, without filling gaps with guesses.
3. **Given** an assessment with multiple published versions, **When** each version is recorded, **Then** each remains separately identifiable and linked to its version history rather than being overwritten.

### User Story 2 - Code governance evidence without conflating evidence states (Priority: P1)

A researcher needs to code governance information consistently while distinguishing what the report documents, explicitly says is absent, does not disclose, leaves unclear, makes unknowable, or marks as not applicable. Evidence quality and uncertainty must remain separate from that status.

**Why this priority**: The dataset measures the quality of public evidence, not the actual existence or effectiveness of undisclosed safeguards.

**Independent Test**: Inspect records covering each status and quality level. Confirm the status, 0/1/2 quality score, uncertainty information, and source evidence can each be interpreted independently.

**Acceptance Scenarios**:

1. **Given** a report that explicitly describes a safeguard with concrete information, **When** it is coded, **Then** it is marked documented and receives quality 2.
2. **Given** a report that mentions a safeguard without enough detail to support it, **When** it is coded, **Then** it is marked documented with quality 1, and any uncertainty is recorded separately.
3. **Given** a report that explicitly says a safeguard is not present, **When** it is coded, **Then** it is marked absent; silence in the report is instead marked not disclosed and is not treated as proof that the safeguard does not exist.
4. **Given** ambiguous wording, inaccessible evidence, or an inapplicable safeguard, **When** it is coded, **Then** unclear, unknown, or not applicable is used as appropriate, with a reason where needed, rather than silently converting the case to absent.

### User Story 3 - Independently verify and reuse coded records (Priority: P2)

A researcher or reviewer needs to trace every substantive governance observation to the exact official source and understand how a human reviewer reached the coding decision. The resulting records must be structured for later loading into the Accountability Data Foundation.

**Why this priority**: Traceability, human review, and compatibility make the research reproducible and support a verified-only import into the Accountability Data Foundation.

**Independent Test**: Select substantive observations across different domains and have a second reviewer locate the source, verify the cited material and coding, and confirm the record can be mapped to the existing data foundation without losing a value.

**Acceptance Scenarios**:

1. **Given** a substantive coded observation, **When** another researcher reviews it, **Then** the researcher can identify the original report and version, follow the source URL, locate the cited page, section, question, or other precise location, and inspect the supporting excerpt or documented search coverage for non-disclosure.
2. **Given** a coded observation, **When** its verification record is inspected, **Then** it shows that a human reviewed the substantive coding and preserves reviewer identity or attribution, verification state, and relevant notes.
3. **Given** a record prepared for later reuse, **When** it is compared with the Accountability Data Foundation's entities and allowed values, **Then** each value has a defined destination or is explicitly flagged for resolution before import, with no silent loss.

### Edge Cases

- A source file is unreadable, incomplete, inaccessible, or is not an official assessment.
- Two files are mirrors, summaries, annexes, or revisions of the same assessment; their relationship must be recorded without silently merging distinct versions.
- The source omits a field, including impact level, score, publication date, update date, version, or system purpose.
- A safeguard is not mentioned anywhere in the reviewed report, or the report explicitly says it is absent.
- A report refers to evidence in a separate document, appendix, or external page that cannot be located or verified.
- The report describes a safeguard in vague or conflicting terms, or mentions it without identifying a method, responsible actor, timing, procedure, or review.
- A safeguard is not applicable, but the report gives no explanation for why.
- The source contains personal or sensitive data information, or human involvement and override information, in separate passages.
- A later publication changes or clarifies an earlier assessment; both the earlier disclosure and later version must remain traceable.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The dataset MUST include each distinct official Canadian government AIA or published version present in the collected raw corpus, which currently contains approximately 14 candidate report files. The final number of distinct assessment/version records MUST follow from documented inclusion and deduplication decisions rather than a fixed target. The dataset MUST record the inclusion, exclusion, duplicate, summary, or non-assessment disposition of every corpus file and the reason; duplicate downloads, summaries, and non-assessment material MUST NOT be counted as separate assessments.
- **FR-002**: The original source documents MUST remain unchanged regardless of file format; all dataset work MUST be kept separate from the source content.
- **FR-003**: The dataset MUST represent every included assessment and published version as a distinct record linked to its responsible government department and assessed system where those identities are available.
- **FR-004**: Each assessment record MUST capture the assessment title, system name, system purpose, decision being automated or supported, affected population, impact level, assessment score where available, publication and update information where available, and assessment version. Unknown or undisclosed values MUST be identified as such rather than inferred.
- **FR-005**: The dataset MUST record personal or sensitive data use, human involvement, and human override information when disclosed, as well as explanation mechanisms, appeal or recourse, bias or performance testing, monitoring, privacy and data governance, consultation, and peer review.
- **FR-006**: Each substantive governance observation MUST identify its applicable governance domain and retain an evidence status from exactly these distinct categories: `documented`, `absent`, `not_disclosed`, `unclear`, `unknown`, and `not_applicable`. These stored values correspond to the display labels “documented,” “absent,” “not disclosed,” “unclear,” “unknown,” and “not applicable.”
- **FR-007**: Evidence status MUST reflect the report: `absent` requires an explicit statement that a safeguard is absent; `not_disclosed` means the safeguard was not found in the reviewed published material; `unclear` means relevant material is ambiguous or insufficient to determine status; `unknown` means status cannot be determined because the source or information is unavailable or uninterpretable; and `not_applicable` means the safeguard does not apply to the assessed context.
- **FR-008**: Each substantive governance observation MUST retain evidence quality separately from status, using only `0`, `1`, `2`, or `NULL`: documented observations MUST normally have quality `1` or `2`; absent and not disclosed observations MUST have quality `0`; unclear and unknown observations MUST have `NULL`; and not applicable observations MUST have `NULL`. Quality `0` MUST NOT be used solely because status is unclear, unknown, or not applicable. A score of 1 means the safeguard is mentioned without sufficient supporting detail; 2 means it is supported by concrete information. Quality describes strength of published evidence, not real-world effectiveness.
- **FR-009**: Each substantive governance observation MUST retain uncertainty separately from status and quality. `unclear` and `unknown` MUST have `uncertainty_flag=true` and a note describing the uncertainty; other statuses MAY also carry uncertainty when warranted. `not_applicable` MUST have `is_applicable=false` and a rationale. A status, quality value, or applicability flag MUST NOT substitute for the separate uncertainty field.
- **FR-010**: Missing published evidence MUST NOT be interpreted or reported as proof that a safeguard does not exist. Explicit absence, non-disclosure, unclear evidence, unknown status, and non-applicability MUST remain distinguishable.
- **FR-011**: Every substantive governance observation MUST be manually verified against the original report by a human before it is considered verified research data. The record MUST preserve a verification state and reviewer attribution.
- **FR-012**: Automated assistance MAY extract objective metadata that is explicitly stated in the source, including filename and format, department and assessment title, published system name, dates, version, impact level, and assessment score. A researcher MUST verify all extracted metadata against the original source. Determining system purpose, decision context, affected population, personal or sensitive data use, human involvement or override, governance meaning, evidence status, evidence quality, uncertainty, and applicability MUST remain human research judgments; automated tools MUST NOT assign or independently determine these values.
- **FR-013**: Each substantive observation MUST be traceable to its original assessment and version and retain the original source URL, precise available source locations, all relevant supporting evidence excerpts, and researcher notes. For a `not disclosed` observation, the record MUST identify the report areas reviewed and MUST NOT fabricate an excerpt; for other cases with no supporting excerpt, the reason MUST be recorded.
- **FR-014**: The dataset MUST preserve publication and update dates as separate facts and retain version lineage where the source provides them. If no date for a date field can be verified, its canonical value MUST remain NULL and the reason MUST be recorded. If verifiable source claims conflict for the same date field, the most recent verifiable date MUST be used as the canonical value, while all conflicting claims remain traceable to their source and precise location. Dates or version details MUST NOT be guessed.
- **FR-015**: The dataset MUST use a structured representation whose assessment, department, system, and governance-observation values can be mapped to the existing MySQL Accountability Data Foundation from Feature 001. Any value without a direct existing destination MUST be explicitly identified for resolution before a later import; it MUST NOT be silently discarded or represented by a misleading value.
- **FR-016**: Dataset definitions and coded records MUST be sufficiently documented for another researcher to repeat the inclusion decision, inspect the cited evidence, understand the status and quality rules, and review the human coding decision.
- **FR-017**: This feature MAY implement local extraction of objective metadata, staging, validation, human verification, verified-data preparation, and transactional MySQL import of verified records only. It MUST NOT scrape additional assessments, perform statistical analysis or prevalence analysis, make ethical or legal compliance judgments, build Power BI visualizations, use ML or LLM classification, or automatically assign governance meaning, evidence quality, uncertainty, or applicability.
- **FR-018**: Official assessment documents MUST be accepted in their original available formats, including PDF, JSON, DOCX, or other formats. Any extracted or converted text MUST remain a derived staging artifact, retain a link to its original file, and be checked by a human against that original before it supports a verified research record.
- **FR-019**: Every physical source file in the corpus MUST receive a unique, non-null internal `source_id` generated by the research project; this ID MUST remain stable and be used in the source manifest, staging files, verified files, evidence coding, and later MySQL import. Each source record MUST also retain its official government identifier as nullable `official_source_id`, filename, file format, responsible department, assessment title, official URL, publication and update dates where available, assessment version where available, and precise page, section, question, paragraph, or equivalent source location for each coded observation. The internal `source_id` MUST NOT be replaced by an official identifier, filename, or URL.
- **FR-020**: For every included assessment version, the dataset MUST contain exactly one coded observation for each defined safeguard domain, including domains marked not disclosed, unknown, or not applicable. When multiple relevant passages occur, the observation MUST retain each separately identifiable excerpt and location and use them together to support the single domain-level status, nullable quality, uncertainty, and applicability judgment.
- **FR-021**: The workflow MUST distinguish four data states: unchanged raw source files; source-linked staging material such as extracted objective metadata or converted text that is not yet verified; verified research data whose substantive governance coding has been manually reviewed; and MySQL-ready/imported records whose fields and allowed values are mapped and validated for Feature 001. Only records in the verified state may be prepared for or loaded into MySQL.
- **FR-022**: Reproduction of a coding decision MUST be supported by the applicable inclusion/disposition rule, source file identity and version, official URL, source format, cited locations and excerpts or documented reviewed scope, coding definitions, separate status/quality/uncertainty/applicability values, researcher notes, and human reviewer attribution and verification state.

### Key Entities

- **Department**: The Canadian government organization responsible for or associated with an assessed system and its published assessment.
- **System**: The government system assessed, including its purpose, decision context, affected population, data use, and human involvement where disclosed.
- **Assessment**: A distinct official assessment document or published version, with title, impact information, dates, version identity, source URL, and lineage.
- **Governance Observation**: A coded observation for a governance domain, with independent status, evidence quality, uncertainty, verification information, and source evidence.
- **Source Evidence**: The original report location and excerpt, or, for non-disclosure, the report areas reviewed and the documented basis for that status.
- **Corpus Disposition**: The inclusion, exclusion, duplicate, or version relationship recorded for each collected source document, with a reason.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of documents in the collected raw corpus have a recorded disposition, and every included distinct assessment/version has a corresponding dataset record.
- **SC-002**: 100% of included assessments record each required metadata field as a source-supported value or explicitly identify it as unavailable, unknown, or not disclosed.
- **SC-003**: 100% of substantive governance observations contain a distinct status and an evidence-quality value consistent with the defined rubric and nullability rules; `unclear`, `unknown`, and `not_applicable` observations have NULL quality, and uncertainty/applicability are recorded separately.
- **SC-004**: 100% of substantive governance observations can be traced to the original assessment and version, source URL, and precise source location or documented reviewed scope; supporting excerpts are retained when source text exists.
- **SC-005**: 100% of substantive governance observations marked verified have human reviewer attribution and verification status; no automated decision assigns their quality or substantive code.
- **SC-006**: For each verified release, a second researcher independently reviews at least one observation from each of the eight safeguard domains (or every observation when fewer than eight exist); the review records the independent coding, cited source/location, and rationale, and any disagreement is documented and resolved before release. The reviewer can reproduce the coding decision from the cited report and documented coding guide without relying on undocumented interpretation.
- **SC-007**: All dataset fields have a defined mapping to the Feature 001 data foundation or are explicitly flagged for resolution before import; no value is silently lost.
- **SC-008**: Comparison of raw source files before and after dataset preparation finds no change to their contents.
- **SC-009**: No scraping, statistical analysis, prevalence claim, ethical or legal compliance determination, ML or LLM classification, or Power BI visualization is produced as part of this feature.
- **SC-010**: Unclear, unknown, and not-applicable observations have NULL evidence quality and are excluded from evidence-quality statistics; none is converted to a zero-value observation.
- **SC-011**: 100% of source files have a unique, non-null internal project `source_id`, and any official government identifier is preserved separately without replacing the internal key.
- **SC-012**: Only a release whose metadata and governance observations have passed required human verification and validation is imported, and the complete release is loaded within a database transaction.

## Assumptions

- The documents already collected under `data/raw/aia_reports/` form the initial candidate corpus; this feature does not discover or collect additional reports.
- The intended dataset includes all distinct eligible official assessments and their published versions in that corpus; duplicates or ineligible documents receive a recorded disposition rather than being silently dropped.
- Researchers assess only what can be established from the original public reports and explicitly linked source material; lack of disclosure does not establish that a safeguard is absent in practice.
- Evidence quality describes support in the published evidence, not real-world safeguard effectiveness, legal compliance, or system safety.
- The Feature 001 Accountability Data Foundation is the intended downstream destination. This feature authorizes only the additive schema changes and verified-only import needed to load the research release; production credentials or unrelated database redesign are out of scope.
- The dataset supports later research but is not a statistically representative sample of Canadian government AI systems and does not include statistical analysis or Power BI visualization.
