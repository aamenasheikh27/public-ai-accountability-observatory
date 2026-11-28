# Feature Specification: Accountability Data Foundation

**Feature Branch**: `001-accountability-data-foundation`

**Created**: 2026-08-15

**Status**: Draft

**Input**: User description: "Create the research data foundation needed to evaluate whether higher-impact Canadian government automated systems document stronger governance safeguards."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Build the evidence base for impact and safeguards (Priority: P1)

A researcher needs to understand which Canadian government departments operate automated or AI-supported systems and how those systems are described in published Algorithmic Impact Assessments (AIAs). The research foundation must capture the assessment metadata, impact levels, and the substantive safeguard information documented in each publication.

**Why this priority**: This is the core mission of the observatory. Without a trustworthy evidence base, no analysis of safeguard strength, impact, or governance patterns is possible.

**Independent Test**: A dataset can be created from a representative set of published government AIAs and reviewed to confirm all core entities are represented: departments, systems, assessments, impact levels, safeguard domains, and evidence references.

**Acceptance Scenarios**:

1. **Given** a published Canadian government AIA, **When** the researcher loads or records it into the research foundation, **Then** the system captures the department, system, assessment version, impact level, and source provenance.
2. **Given** multiple published AIAs from the same department, **When** the researcher compares them, **Then** the system preserves each assessment as a distinct record and does not overwrite earlier versions with later revisions.
3. **Given** a system with documented safeguards across multiple domains, **When** the researcher reviews the dataset, **Then** each safeguard domain is represented distinctly and can be analyzed separately.

---

### User Story 2 - Assess whether high-impact systems document stronger safeguards (Priority: P1)

A researcher must compare the documented safeguard evidence across systems with different impact levels to determine whether higher-impact systems appear to document stronger governance controls or weaker evidence of oversight and recourse.

**Why this priority**: This is the central empirical question of the project and the primary reason the data foundation exists.

**Independent Test**: A researcher can query the dataset for high-impact systems and identify the safeguard domains and evidence quality associated with human oversight, appeal and recourse, and other governance controls.

**Acceptance Scenarios**:

1. **Given** a set of systems with varying impact levels, **When** the researcher compares their safeguard documentation, **Then** the dataset supports comparisons by impact level without collapsing distinct safeguard domains into one overall score.
2. **Given** a high-impact system with limited evidence of human oversight, **When** the researcher asks whether it has weak safeguards, **Then** the result reflects the documented evidence and its quality, not a claim that the system is ethically or legally compliant.
3. **Given** a system with unclear or absent recourse language, **When** the researcher asks whether appeal or recourse is documented, **Then** the system distinguishes unclear, missing, unknown, not-applicable, and absent states instead of forcing a single binary answer.

---

### User Story 3 - Identify uncertainty, missing disclosure, and outdated assessments (Priority: P2)

A researcher needs to identify which safeguard domains contain the most missing or uncertain information, which assessments may be outdated, and where published evidence is thin or unsupported.

**Why this priority**: Uncertainty and documentation gaps are central to the observatory’s findings and must be reported accurately rather than silently treated as negative evidence.

**Independent Test**: The dataset can be filtered to missing, unclear, unknown, and multiple-version assessment states and the results show that each category is retained separately.

**Acceptance Scenarios**:

1. **Given** a safeguard described with vague wording but no method, actor, or review mechanism, **When** the researcher reviews the coded record, **Then** the evidence quality is scored as 1 and the missing detail is preserved as an uncertainty condition.
2. **Given** an assessment that exists in multiple revisions, **When** the researcher reviews the timeline, **Then** the system preserves each version and flags possible outdated or superseded assessments without overwriting earlier records.
3. **Given** a safeguard not mentioned at all, **When** the researcher inspects the record, **Then** the system marks it as absent, not disclosed, or otherwise distinct from a missing or unknown status according to the evidence available.

---

### User Story 4 - Support evidence-based policy interpretation (Priority: P2)

A researcher, analyst, or policy reviewer must be able to draw conclusions about documented governance safeguards without making unsupported claims about real-world ethics, safety, or legal compliance.

**Why this priority**: The project is about evaluating published disclosures and evidence quality, not making normative judgments about system safety in practice.

**Independent Test**: A policy summary can reference the dataset’s findings while clearly stating that conclusions are limited to publicly documented evidence and observational patterns.

**Acceptance Scenarios**:

1. **Given** a finding about a pattern in documented safeguards, **When** the researcher summarizes the result, **Then** the summary is tied back to the specific assessments and evidence records that support it.
2. **Given** an assessment with a strong evidence score, **When** the researcher evaluates the evidence, **Then** the score reflects only documented method, actor, frequency, procedure, or review mechanism and does not assume wider compliance.
3. **Given** a sparse or small observational dataset, **When** the researcher interprets the results, **Then** the findings acknowledge the data limitations and qualitative uncertainty.

---

### Edge Cases

- What happens when a system appears in multiple versions of an AIA and the later version supersedes the earlier one?
- How does the system handle a safeguard that is implicitly mentioned but never clearly described?
- What happens when a department, system name, or assessment title changes but the underlying system remains the same?
- How does the system represent a safeguard discussed in one section of an assessment but referenced elsewhere without detail?
- What happens when a relevant safeguard is clearly not applicable to a system but the assessment does not provide a reason?
- How should the dataset treat a safeguard that is omitted in a published AIA but later clarified in a separate government release?
- What if two auditors code the same safeguard differently due to wording ambiguity?
- How does the system preserve evidence when a document is revised, withdrawn, or replaced?
- What happens when an assessment is missing the impact level or its impact classification is contested?
- What if a system is not fully automated but includes AI-supported decision support or automation features?

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The system MUST represent Canadian government departments as distinct organizational entities and link them to the systems they operate or oversee.
- **FR-002**: The system MUST represent automated or AI-supported systems as distinct research objects, including their operational context and department affiliation.
- **FR-003**: The system MUST represent published Algorithmic Impact Assessments as distinct documents, each associated with a system and a department where applicable.
- **FR-004**: The system MUST preserve assessment versions and revisions without overwriting earlier records, so historical and current versions remain distinguishable.
- **FR-005**: The system MUST record impact level information for each assessment or system in a way that supports comparison across systems and over time.
- **FR-006**: The system MUST structure safeguard domains as distinct analytical categories, rather than collapsing all governance provisions into a single ethicality score.
- **FR-007**: The system MUST support coded observations for each safeguard domain, including whether the safeguard is documented, absent, not disclosed, unclear, unknown, or not applicable.
- **FR-008**: The system MUST capture evidence published for each safeguard, including the specific source excerpt or supporting text used to justify the observation.
- **FR-009**: The system MUST assign evidence quality using the constitution’s 0/1/2 rubric for every substantive coded observation.
- **FR-010**: The system MUST maintain uncertainty separately from absence and missing disclosure so that silence, ambiguity, and explicit denial are not conflated.
- **FR-011**: The system MUST preserve source provenance for every coded observation, including the assessment identifier, document citation, source URL, version, and source location used for the judgment.
- **FR-012**: The system MUST retain traceability from a coded observation to the original source assessment and the precise source location where the evidence was found.
- **FR-013**: The system MUST support analysis of whether higher-impact systems document stronger safeguards without inferring hidden real-world compliance or ethical quality from the published record.
- **FR-014**: The system MUST support queries that examine weak evidence of human oversight, unclear recourse mechanisms, missing information in certain safeguard domains, and outdated assessments.
- **FR-015**: The system MUST distinguish missing disclosure from evidence of no safeguard so that non-disclosure does not automatically imply non-existence.
- **FR-016**: The system MUST allow fairness, privacy, autonomy, contestability, and responsibility to be analyzed as separate dimensions rather than merged into a single composite measure.
- **FR-017**: The system MUST support documentation of coding rationale, human review status, and any disagreements or uncertainty in interpretation where relevant.
- **FR-018**: The system MUST allow analysts to distinguish between published documentation and any external legal, technical, or ethical claims that are not directly supported by the assessment text.
- **FR-019**: The system MUST support a research workflow in which a coded observation can be linked to a specific assessment, specific document section, and reviewer verification step.
- **FR-020**: The system MUST support descriptive and comparative research questions about safeguard evidence patterns without depending on automated legal or compliance judgments.
- **FR-021**: The system MUST separately record evidence status, evidence quality, and uncertainty so that a safeguard can be documented with weak support, ambiguous wording, or no published evidence without collapsing those concepts into one value.

### Key Entities *(include if feature involves data)*

- **Department**: A Canadian government department or agency associated with a system or assessment. Includes organizational identity and metadata needed to compare departmental patterns.
- **System**: An automated or AI-supported government system under evaluation. Includes the system identity, operational description, department affiliation, and linkage to published assessments.
- **Assessment**: A published Algorithmic Impact Assessment or equivalent government assessment record. Includes document metadata, publication date, version, version history, and source provenance.
- **Impact Level**: The published impact classification assigned to a system or assessment. Supports comparison between lower- and higher-impact systems.
- **Safeguard Domain**: A governance or control category such as oversight, human review, appeal or recourse, notice, monitoring, or other documented safeguards.
- **Evidence Record**: The published text or supporting documentation used to justify a safeguard observation, with a source reference and context.
- **Observation**: A substantive coded judgment about whether a safeguard is present, absent, unclear, unknown, missing, or not applicable, along with the evidence quality score.
- **Evidence Quality Score**: The standardized 0/1/2 rating indicating how strongly the published assessment supports the safeguard claim.
- **Uncertainty State**: A distinct status used when information is vague, incomplete, or otherwise not confidently interpretable.
- **Source Provenance**: The documentation trail showing where the observation came from, including document name, citation, page, section, and assessment version.
- **Assessment Version**: A distinct published revision of an assessment or related update that must be preserved as a historical record rather than overwritten.

## Clarified Research Definitions

### 1. Evidence Status

The project must treat evidence status as a distinct field from evidence quality. The following statuses are defined and must remain distinguishable:

- **Safeguard documented**: The assessment explicitly describes a safeguard in a way that can be coded as present and supported by some level of evidence. This is not automatically a perfect or comprehensive safeguard; it only means that the assessment text provides some documentation.
- **Safeguard absent**: The assessment explicitly states that the safeguard is not present, not used, or not available. This is a direct negative claim in the document and is different from silence.
- **Not disclosed**: The assessment does not mention the safeguard at all, or the relevant context is absent from the publication. This is not treated as proof of absence.
- **Unclear**: The text mentions a concept relevant to the safeguard but does so in a vague, ambiguous, or incomplete way that prevents a confident coding decision.
- **Unknown**: The project cannot determine the status because the relevant source is missing, inaccessible, incomplete, or otherwise not interpretable.
- **Not applicable**: The safeguard is not relevant to the system’s function, risk profile, or deployment context. This must be tracked as a separate applicability status and must not be mistaken for absence or non-disclosure.

### 2. Evidence Quality

Evidence quality is measured separately from uncertainty and status. The project uses the constitution’s rubric:

- **0 = absent or not disclosed**: No evidence is found, or the safeguard is not disclosed in the assessment. This score indicates the assessment does not provide support for the safeguard in the published record.
- **1 = safeguard claimed but insufficiently supported**: The assessment references the safeguard, but the record lacks concrete detail such as method, actor, frequency, procedure, evidence, or review mechanism.
- **2 = safeguard described with concrete supporting detail**: The assessment provides concrete information about how the safeguard works, who is responsible, when it is applied, what procedure is followed, or how it is reviewed or verified.

Evidence quality and uncertainty are separate dimensions. A safeguard can be documented with quality 1 or 2 while still being uncertain in interpretation, and a safeguard can be not disclosed or unknown while having quality 0 for the published record. In all cases, quality reflects the strength of the published evidence, not whether the safeguard is effective in practice.

### 3. Source Traceability

Every substantive coded observation must retain minimum provenance sufficient for independent review. At a minimum, the project must preserve:

- assessment identity or unique assessment record identifier
- official assessment title and department or issuing body
- source URL or document locator where available
- publication date and assessment version identifier or date
- exact source location where possible, including section, subsection, page, or PDF anchor
- the relevant evidence excerpt or direct quotation used to justify the coding decision
- reviewer or coder identity and verification status, when a human review step is recorded
- any notes that explain how the observation was interpreted

This provenance must be retained for every judgment that is more than a simple metadata capture. Observations without traceable source text may not be treated as substantive evidence claims.

### 4. Assessment Versions

Multiple versions of the same assessment must be preserved as distinct records rather than silently overwritten. The project must maintain a versioned record of the assessment lifecycle, including predecessor, successor, publication date, and supersession status. A newer version may replace an older one as the active record for current analysis, but the older record must remain available for historical comparison, transparency, and auditability.

### 5. Outdated Assessments

An assessment may be flagged as potentially outdated when there is evidence that a newer version exists, the document is clearly superseded, or the assessment’s publication date is materially stale relative to the system’s current public description. A flag of “potentially outdated” must be explicit and evidence-based and must not be treated as proof that the system is non-compliant, unsafe, unfair, or ineffective. It is a signal for review, not a substantive finding about system performance.

### 6. Safeguard Domains

Safeguard domains are analytical categories used to structure the evidence base. They are not a single unified ethics score and may overlap. The project must use the following boundaries as working definitions:

- **Human oversight**: direct human review, intervention, sign-off, or authority over decisions or actions.
- **Explanation**: the degree to which a system or decision-maker provides understandable reasons, explanations, or explanations of process to affected persons or operators.
- **Appeal/recourse**: complaint handling, review, correction, challenge, reconsideration, or access to redress.
- **Bias/performance testing**: testing for discrimination, disparate impacts, accuracy, error rates, fairness, or performance drift.
- **Monitoring**: post-deployment monitoring, audit review, performance tracking, or review over time.
- **Privacy/data governance**: data minimization, access control, retention, security, purpose limitation, or oversight of personal information handling.
- **Consultation**: stakeholder engagement, public consultation, affected-community input, or advisory processes.
- **Peer review**: independent expert review, external assurance, validation, challenge, or governance review by qualified peers.

These domains may overlap, but each coding decision must be tied to the published text and must not be inferred from a generic claim that the system is “ethical” or “responsible.”

### 7. Missing Evidence Versus Negative Evidence

Failure to find published evidence does not prove that a safeguard does not exist. The project must distinguish between:

- **not disclosed**: no evidence was found in the published assessment
- **missing/unknown**: the evidence record is ambiguous or incomplete
- **absent**: the assessment explicitly says the safeguard is absent or unavailable

This distinction is required so that uncovered or undocumented governance controls are not misread as evidence that the system lacks them.

### 8. Applicability

A safeguard can be coded as **not applicable** when it is irrelevant to the system type, decision function, or documented operational context. Not-applicable cases must be preserved as a separate status and tracked with a rationale. They must not be treated as evidence of failure, absence, or poor coverage and must not artificially reduce evidence-quality or coverage statistics unless the project’s analysis explicitly chooses to exclude them from a given denominator.

### 9. Duplicate Systems and Assessments

The project must distinguish between several scenarios:

- **Same system with multiple assessment versions**: these are one system entity with multiple assessment-version records and a clear version lineage.
- **Different systems with similar names**: these must be treated as distinct records unless a trusted source establishes they are the same system; similarity alone is insufficient.
- **Duplicate publication records**: if the same assessment appears more than once because of mirrored URLs, duplicated government notices, or metadata replication, the project must record the duplicate status and canonical source without silently merging different records.

The distinction between duplicate records and versioned records must be explicit and auditable.

### 10. Research Interpretation

The project evaluates the strength of published documentation, not whether a government system is actually safe, ethical, effective, or legally compliant. Analyses must be limited to documented governance evidence, published safeguards, and the quality of that evidence; they must not infer hidden compliance, underlying performance, or ethical status from the absence of a citation or a weak evidence record.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Every substantive coded safeguard observation is traceable to a specific published assessment and evidence source location.
- **SC-002**: At least 95% of safeguard observations can be assigned a distinct status among absent, missing, unclear, unknown, not-applicable, and present without collapsing categories.
- **SC-003**: Every substantive coded observation has an evidence quality score of 0, 1, or 2 based on the constitution’s rubric.
- **SC-004**: The dataset preserves all known assessment versions so that historical and current records can be compared without loss of provenance.
- **SC-005**: Researchers can answer at least the core research questions defined in the feature purpose using the dataset without making unsupported claims about legal compliance or real-world system ethics.
- **SC-006**: The system distinguishes documentation gaps from direct evidence of absence, such that missing disclosure is not treated as proof that a safeguard does not exist.
- **SC-007**: The research capability supports separate analysis of fairness, privacy, autonomy, contestability, and responsibility rather than a single composite ethicality measure.
- **SC-008**: The final research dataset and outputs clearly document the limits of the observational sample, including small size, incomplete publication coverage, and potential outdated or missing records.

## Assumptions

- Canadian public sector AIAs are the primary source of truth for this initial research scope.
- Published assessments and associated metadata are available in a form suitable for evidence-based analysis.
- The project is intentionally limited to documented governance evidence and does not claim to determine actual system safety, legality, or ethics beyond the published record.
- Some assessments may be missing information or may use ambiguous wording, and the system must handle that uncertainty without forcing a false conclusion.
- The core objective is descriptive and comparative analysis, not automated legal assessment or machine-based classification.
- Research outputs will be reviewed by human analysts before being treated as final evidence claims.
