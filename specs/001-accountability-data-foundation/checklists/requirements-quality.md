# Requirements Quality Checklist: Accountability Data Foundation

This checklist tests the quality and completeness of the feature requirements and plan before implementation. It does not test whether the implementation has already been completed.

## High-priority requirement quality checks

- [ ] Does the specification distinguish clearly between evidence status and evidence quality, such that a safeguard can be documented, absent, unknown, unclear, or not applicable without collapsing those concepts into one field? [Priority; evidence traceability and semantic precision]
- [ ] Does the specification distinguish missing disclosure from explicit safeguard absence, so silence or non-disclosure is not treated as evidence that the safeguard does not exist? [Priority; missing disclosure vs absence]
- [ ] Are unclear, unknown, and not-applicable observations defined as distinct states, with explicit handling for ambiguous wording, incomplete sources, and irrelevant safeguards? [Priority; uncertainty and applicability]
- [ ] Does the specification require assessment-version preservation and explicit supersession tracking so earlier records are retained instead of overwritten? [Priority; version preservation]
- [ ] Are duplicate assessment records and duplicate publications separated from legitimate versioned records, with rules for canonical source selection and auditability? [Priority; duplicate handling]
- [ ] Does the specification require source provenance for every substantive judgment, including assessment identity, document citation, URL, version, section/page, evidence excerpt, and reviewer notes? [Priority; source provenance]
- [ ] Are impact levels represented as published classifications that support comparative analysis without implying hidden real-world compliance, safety, or legality? [Priority; impact-level representation]
- [ ] Do safeguard domains remain analytically distinct categories rather than being collapsed into a single ethics score or aggregate metric? [Priority; safeguard-domain separation]
- [ ] Does the project explicitly prevent unsupported ethical, legal, or safety conclusions and require conclusions to stay limited to documented evidence and observed patterns? [Priority; unsupported conclusions]
- [ ] Are reproducibility requirements explicit enough to require version-controlled schema, validation scripts, fixture data, and analytical views? [Priority; reproducibility]
- [ ] Are database normalization and relational integrity requirements clear enough to avoid duplicated entity records, ambiguous joins, and weakly structured evidence data? [Priority; database normalization]
- [ ] Are analytical-view requirements specified as deterministic, reviewable outputs that support downstream analysis and not just ad hoc reporting? [Priority; analytical-view requirements]
- [ ] Are fixture-data requirements defined as synthetic validation data for schema and query behavior, not as a substitute for the real research corpus? [Priority; fixture-data requirements]
- [ ] Are validation rules defined for provenance completeness, status/value constraints, duplicate detection, and evidence-quality assignment before implementation begins? [Priority; validation requirements]
- [ ] Is the MVP scope constrained to a small, manually reviewed, research-oriented dataset instead of a production-scale or full-population claim? [Priority; MVP scope constraints]

## Requirement Completeness

- [ ] Are the required research entities fully specified and distinct: department, AI system, assessment, assessment version, safeguard domain, and safeguard observation? [Completeness; Spec §FR-001 to FR-020; Plan §Data Model Design]
- [ ] Does the specification clearly define how assessment versions are preserved, rather than overwritten, across updates and supersession events? [Completeness; Spec §FR-004; Spec §Clarified Research Definitions §4]
- [ ] Are all evidence-status states explicitly defined and distinct: documented, absent, not disclosed, unclear, unknown, and not applicable? [Completeness; Spec §Clarified Research Definitions §1]
- [ ] Is the evidence-quality rubric explicitly defined and applied to every substantive coded observation, including the 0/1/2 meanings? [Completeness; Spec §FR-009; Spec §Clarified Research Definitions §2]
- [ ] Does the specification require source provenance for every substantive coded observation, including assessment identity, source URL, source location, evidence excerpt, version, and reviewer notes? [Completeness; Spec §FR-011; Spec §FR-012; Spec §Clarified Research Definitions §3]
- [ ] Are the required analytical views explicitly named and scoped as database outputs rather than application features? [Completeness; Plan §Required analytical views]
- [ ] Does the requirement set define how duplicate assessment records and duplicate publication records should be distinguished from legitimate versioned records? [Completeness; Spec §Clarified Research Definitions §9]
- [ ] Are the minimum research questions and analytical use cases defined clearly enough to guide schema and query design? [Completeness; Spec §User Scenarios & Testing; Plan §Research objective]
- [ ] Does the specification define the project boundary that excludes unsupported ethical, legal, and safety conclusions? [Completeness; Spec §FR-018; Spec §Clarified Research Definitions §10]
- [ ] Is the MVP scope limit clearly stated as a small manually verified corpus, not a full real dataset? [Completeness; Spec §Assumptions; Plan §MVP scope]

## Requirement Clarity

- [ ] Is the distinction between evidence status and evidence quality stated clearly enough that implementation cannot collapse them into a single field? [Clarity; Spec §FR-021; Spec §Clarified Research Definitions §1 and §2]
- [ ] Is the distinction between missing disclosure and safeguard absence stated precisely, without allowing silence to be interpreted as negative evidence? [Clarity; Spec §FR-015; Spec §Clarified Research Definitions §7]
- [ ] Are unclear, unknown, and not-applicable observations explicitly separated so they are not treated as equivalent to documented or absent states? [Clarity; Spec §Clarified Research Definitions §1 and §8]
- [ ] Does the spec define what counts as a “substantive coded observation” and what minimum source data is required to qualify as such? [Clarity; Spec §Clarified Research Definitions §3]
- [ ] Is the meaning of “not applicable” precise enough to avoid statistical distortion or accidental reduction of coverage statistics? [Clarity; Spec §Clarified Research Definitions §8]
- [ ] Is the concept of a “potentially outdated assessment” defined as an evidence-based review flag rather than a substantive claim about system safety or compliance? [Clarity; Spec §Clarified Research Definitions §5]
- [ ] Are the safeguard-domain boundaries described with enough specificity that coding does not collapse different governance concepts into a single category? [Clarity; Spec §Clarified Research Definitions §6]
- [ ] Is the project’s documented-evidence scope stated clearly enough to distinguish publication analysis from real-world moral or legal evaluation? [Clarity; Spec §FR-018; Spec §Clarified Research Definitions §10]
- [ ] Are impact levels defined as published classifications that support comparison without implying inherent system performance or legality? [Clarity; Spec §FR-005; Spec §Key Entities]
- [ ] Are the research limitations and small-observational-data caveats stated clearly enough that conclusions remain modest and reproducible? [Clarity; Spec §User Story 4; Plan §Statistical humility]

## Requirement Consistency

- [ ] Do the evidence-status, evidence-quality, and uncertainty requirements align without contradiction across the spec and plan? [Consistency; Spec §FR-009, FR-010, FR-021; Plan §Data Model Design]
- [ ] Do the version-preservation requirements align with the duplicate-handling requirements, avoiding the risk of silent overwrite or accidental merging? [Consistency; Spec §FR-004; Spec §Clarified Research Definitions §4 and §9; Plan §Data Model Design]
- [ ] Do the provenance requirements align with the evidence-record definition and the “human verification” requirement? [Consistency; Spec §FR-011, FR-017, FR-019; Plan §Manual verification workflow]
- [ ] Do the research-scope and non-goal statements align with the requirement to avoid machine learning, LLM classification, scraping, and automated compliance judgments? [Consistency; Spec §Assumptions; Plan §Non-goals]
- [ ] Do the relationship requirements align with the intended database normalization and the separation of system, assessment, and evidence record? [Consistency; Plan §Core entity model]
- [ ] Does the plan keep the database as the authoritative system-of-record while limiting Python to validation and export tasks, without contradicting the research requirement? [Consistency; Plan §Technical Context; Plan §Python usage]
- [ ] Do the status definitions and the evidence-quality rubric align with the plan’s validation expectations and with the constitution’s rules? [Consistency; Plan §Validation Approach; Constitution Check]

## Acceptance Criteria Quality

- [ ] Are measurable outcomes defined for evidence traceability, quality scoring, version retention, and distinct status handling? [Acceptance Criteria; Spec §Success Criteria SC-001 to SC-008]
- [ ] Does the specification define measurable success criteria for preserving assessment versions and preventing silent overwrite? [Acceptance Criteria; Spec §SC-004]
- [ ] Does the specification define measurable criteria for distinct status assignment and non-collapsing of evidence states? [Acceptance Criteria; Spec §SC-002; SC-006]
- [ ] Does the specification define measurable criteria for provenance completeness and evidence traceability? [Acceptance Criteria; Spec §SC-001]
- [ ] Are the analytical outcomes stated in a way that requires traceable evidence and not just a summary conclusion? [Acceptance Criteria; Spec §SC-005]
- [ ] Does the specification define measurable outcomes for research limitations and dataset transparency, rather than assuming a large or complete evidence base? [Acceptance Criteria; Spec §SC-008]

## Scenario Coverage

- [ ] Are alternate assessment states covered, including multiple versions, superseded records, or outdated records? [Coverage; Spec §Edge Cases; Spec §Clarified Research Definitions §4 and §5]
- [ ] Are exception scenarios covered for vague or ambiguous safeguard wording, missing context, and incomplete evidence? [Coverage; Spec §Edge Cases; Spec §Clarified Research Definitions §1 and §7]
- [ ] Are recovery or review scenarios specified where a record is revised, retracted, or corrected after publication? [Coverage; Spec §Edge Cases; Spec §Clarified Research Definitions §4 and §9]
- [ ] Are system-identity edge cases covered, including similar names, duplicate records, and historical records tied to one system? [Coverage; Spec §Edge Cases; Spec §Clarified Research Definitions §9]
- [ ] Are applicability scenarios covered for when a safeguard is relevant, irrelevant, or not documented at all? [Coverage; Spec §Edge Cases; Spec §Clarified Research Definitions §8]
- [ ] Are data-quality and provenance failure cases specified, such as missing URLs, missing sections, or an unreviewed observation? [Coverage; Plan §Validation requirements; Spec §FR-011]

## Edge Case Coverage

- [ ] Does the specification define what happens when an assessment is revised, superseded, or withdrawn? [Edge Cases; Spec §Edge Cases; Spec §Clarified Research Definitions §4]
- [ ] Does it define how the project handles a safeguard that is implicitly present but not clearly described? [Edge Cases; Spec §Edge Cases; Spec §Clarified Research Definitions §1]
- [ ] Does it define behavior when a safeguard is relevant to the system function but missing from public documentation? [Edge Cases; Spec §Edge Cases; Spec §Clarified Research Definitions §7 and §8]
- [ ] Does it define how similar-named systems are distinguished so that records do not merge incorrectly? [Edge Cases; Spec §Edge Cases; Spec §Clarified Research Definitions §9]
- [ ] Does it define how duplicate publication records are managed without silent merging? [Edge Cases; Spec §Edge Cases; Spec §Clarified Research Definitions §9]
- [ ] Are missing impact-level and contested impact classification cases explicitly handled as data-quality scenarios? [Edge Cases; Spec §Edge Cases]

## Non-Functional and Research Constraints

- [ ] Are reproducibility requirements specified clearly enough to require version-controlled schema, input data handling, and analytical view definitions? [Non-Functional; Constitution Check; Plan §SQL File Organization and Version Control; Plan §Reproducibility mandatory]
- [ ] Are the database normalization and relationship requirements explicit enough to support relational integrity and avoid duplicate or ambiguous entity records? [Non-Functional; Plan §Data Model Design; Plan §Database Architecture]
- [ ] Are the analytical-view requirements specific enough that the final outputs can be tested and reviewed without ambiguity? [Non-Functional; Plan §Required analytical views]
- [ ] Is the fixture-data strategy defined as a synthetic validation dataset rather than the real research corpus? [Non-Functional; Plan §Fixture Data Strategy]
- [ ] Does the plan define how validation checks protect the project from unsupported conclusions and weak evidence claims? [Non-Functional; Plan §Validation Approach]
- [ ] Does the requirement set constrain the MVP to small scale and manual verification, avoiding over-engineering and unnecessary technology? [Non-Functional; Spec §Assumptions; Plan §Constraints; Plan §MVP scope]

## Dependencies and Assumptions

- [ ] Are the assumptions about public assessment availability and manual verification explicit enough to set realistic project boundaries? [Assumption; Spec §Assumptions]
- [ ] Is it clear that the project is dependent on the published assessment record rather than hidden operational evidence? [Dependency; Spec §FR-018; Spec §Clarified Research Definitions §10]
- [ ] Are the required external dependencies and the project type limited to research-oriented SQL infrastructure rather than broader system architecture? [Dependency; Plan §Technical Context]
- [ ] Are the accepted boundaries for Python usage and for the database system clearly defined so that implementation does not drift into application development? [Dependency; Plan §Technical Context; Plan §Python usage]

## Ambiguities and Conflicts

- [ ] Are there any unresolved ambiguities around whether a “documented safeguard” must be supported by direct evidence or can rely only on a general mention? [Ambiguity; Spec §Clarified Research Definitions §1 and §2]
- [ ] Are there any unresolved conflicts between evidence status and evidence quality that would allow them to be collapsed during implementation? [Conflict; Spec §FR-021; Spec §Clarified Research Definitions §1 and §2]
- [ ] Are there any unresolved gaps in the rules for assessing duplicate records, superseded records, and historical versions? [Gap; Spec §Clarified Research Definitions §9]
- [ ] Are there any unresolved gaps in the rules for “not applicable” safeguards and their effect on summary statistics and coverage metrics? [Gap; Spec §Clarified Research Definitions §8]
- [ ] Are there any unresolved ambiguities around how to flag assessments as outdated without crossing into unsupported claims? [Ambiguity; Spec §Clarified Research Definitions §5]
- [ ] Are all requirements framed around the published document evidence and not around the real-world function or compliance status of the system? [Ambiguity; Spec §FR-013; Spec §Clarified Research Definitions §10]

## Final Readiness Check

- [ ] Based on the specification and plan alone, could an implementer reasonably determine the required data structure, validation logic, and analysis boundaries without guessing? [Readiness]
- [ ] Are the requirements specific enough to proceed to implementation planning without additional clarification on core evidence semantics? [Readiness]
- [ ] Are there any remaining requirement gaps that would likely cause implementation drift, misclassification, or unsupported conclusions if not resolved first? [Gap; final reviewer assessment]
