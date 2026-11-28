# Relational Data Model: Accountability Data Foundation

## Overview

The data model keeps the observatory’s evidence record separate from the system and version metadata. The design relies on primary keys and foreign keys to model relationships and to preserve provenance and history without overwriting earlier assessment versions.

## Core entity model

### 1. departments

```sql
CREATE TABLE departments (
    department_id BIGINT PRIMARY KEY AUTO_INCREMENT,
    department_name VARCHAR(255) NOT NULL,
    department_short_name VARCHAR(100),
    department_url VARCHAR(500),
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
```

Purpose:
- Represent the department or agency responsible for the assessed system.

### 2. ai_systems

```sql
CREATE TABLE ai_systems (
    system_id BIGINT PRIMARY KEY AUTO_INCREMENT,
    department_id BIGINT NOT NULL,
    system_name VARCHAR(255) NOT NULL,
    system_description TEXT,
    system_type VARCHAR(100),
    is_ai_supported BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_ai_systems_department
        FOREIGN KEY (department_id) REFERENCES departments(department_id)
);
```

Purpose:
- Represent the underlying government automated or AI-supported system.

### 3. assessments

```sql
CREATE TABLE assessments (
    assessment_id BIGINT PRIMARY KEY AUTO_INCREMENT,
    system_id BIGINT NOT NULL,
    department_id BIGINT,
    assessment_title VARCHAR(255) NOT NULL,
    assessment_url VARCHAR(500) NOT NULL,
    publication_date DATE,
    version_number VARCHAR(50),
    version_label VARCHAR(100),
    version_date DATE,
    is_current_version BOOLEAN NOT NULL DEFAULT FALSE,
    supersedes_assessment_id BIGINT NULL,
    impact_level VARCHAR(50),
    source_status VARCHAR(50),
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_assessments_system
        FOREIGN KEY (system_id) REFERENCES ai_systems(system_id),
    CONSTRAINT fk_assessments_department
        FOREIGN KEY (department_id) REFERENCES departments(department_id),
    CONSTRAINT fk_assessments_supersedes
        FOREIGN KEY (supersedes_assessment_id) REFERENCES assessments(assessment_id)
);
```

Purpose:
- Store each assessment record as an individual published document.
- Preserve version lineage and multiple revisions without overwriting newer or older records.

### 4. safeguard_domains

```sql
CREATE TABLE safeguard_domains (
    domain_id BIGINT PRIMARY KEY AUTO_INCREMENT,
    domain_code VARCHAR(100) NOT NULL UNIQUE,
    domain_name VARCHAR(150) NOT NULL,
    domain_definition TEXT NOT NULL,
    sort_order INT NOT NULL
);
```

Purpose:
- Define the domains used for coded observations: human oversight, explanation, appeal/recourse, bias/performance testing, monitoring, privacy/data governance, consultation, and peer review.

### 5. safeguard_evidence

```sql
CREATE TABLE safeguard_evidence (
    evidence_id BIGINT PRIMARY KEY AUTO_INCREMENT,
    assessment_id BIGINT NOT NULL,
    domain_id BIGINT NOT NULL,
    evidence_status VARCHAR(50) NOT NULL,
    evidence_quality TINYINT NOT NULL,
    uncertainty_flag BOOLEAN NOT NULL DEFAULT FALSE,
    uncertainty_note TEXT,
    is_applicable BOOLEAN NOT NULL DEFAULT TRUE,
    applicability_note TEXT,
    evidence_excerpt TEXT,
    source_url VARCHAR(500),
    source_page_or_section VARCHAR(255),
    researcher_notes TEXT,
    reviewed_by VARCHAR(255),
    reviewed_at TIMESTAMP NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_safeguard_evidence_assessment
        FOREIGN KEY (assessment_id) REFERENCES assessments(assessment_id),
    CONSTRAINT fk_safeguard_evidence_domain
        FOREIGN KEY (domain_id) REFERENCES safeguard_domains(domain_id)
);
```

Purpose:
- Store each coded safeguard observation, including its evidence status, quality, uncertainty, applicability, and provenance.

## Relationship model

The model intentionally distinguishes the following layers:

- Department: organization
- AI system: underlying system entity
- Assessment: individual published AIA record
- Assessment version: distinct row in `assessments` with version metadata
- Safeguard domain: analytical category
- Safeguard evidence observation: coded judgment tied to a specific assessment and domain

This allows the project to answer research questions without collapsing all governance information into a single value.

## Constraints and validation expectations

The database design should enforce the following logical validation rules:

- `evidence_quality` must be in the set `{0, 1, 2}`
- `evidence_status` must be one of `documented`, `absent`, `not_disclosed`, `unclear`, `unknown`, `not_applicable`
- `impact_level` must be drawn from an allowed impact-level reference table or validated list
- `assessments` should never silently overwrite earlier versions; version records must remain distinct
- `source_url`, `source_page_or_section`, and `evidence_excerpt` should be required for substantive safeguards, not optional metadata only
- `not_applicable` must remain distinct from `absent` and `not_disclosed`
- `uncertainty_flag` must not be conflated with evidence quality

## Evidence status vs. evidence quality

The model keeps evidence status and evidence quality as separate fields so that implementation cannot collapse them into a single categorical value.

- `evidence_status` answers: what is the status of the documented evidence in the published record?
  - values include `documented`, `absent`, `not_disclosed`, `unclear`, `unknown`, and `not_applicable`
- `evidence_quality` answers: how strong is the evidence in the published text?
  - values are limited to `0`, `1`, or `2`
- `uncertainty_flag` and `uncertainty_note` capture ambiguity independently from both status and quality.
- `not_applicable` is treated as a separate applicability condition, not as an absence or a disclosure failure.

This design preserves the constitutional distinction between a claim being documented, a claim being weakly supported, and a claim being genuinely uncertain or irrelevant.

## Reference data expectations

The design should include reference tables or static inserts for:

- valid impact levels
- valid evidence statuses
- valid safeguard domains
- valid evidence quality values

## Example analysis queries supported by the model

- Which systems have the highest documented impact levels?
- Which high-impact systems have weaker human oversight evidence?
- Which safeguards are most often marked as unclear or not disclosed?
- Which assessments are currently active versus superseded?
- Which safeguard domain has the highest proportion of evidence quality 1 or 0 records?

## Analytical view design principles

The relational model is designed to support downstream analytical views without embedding analysis logic directly into the source tables. Views should remain read-only and should rely on standard SQL aggregation and filtering. They should never modify or overwrite the original evidence rows.
