-- Core relational schema for the Accountability Data Foundation.
-- MySQL 8 is the authoritative relational layer.

CREATE TABLE IF NOT EXISTS departments (
    department_id BIGINT NOT NULL AUTO_INCREMENT,
    department_name VARCHAR(255) NOT NULL,
    department_short_name VARCHAR(100) NULL,
    department_url VARCHAR(500) NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (department_id),
    UNIQUE KEY uq_departments_name (department_name)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS ai_systems (
    system_id BIGINT NOT NULL AUTO_INCREMENT,
    department_id BIGINT NOT NULL,
    system_name VARCHAR(255) NOT NULL,
    system_description TEXT NULL,
    system_type VARCHAR(100) NULL,
    is_ai_supported BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (system_id),
    UNIQUE KEY uq_ai_systems_department_name (department_id, system_name),
    CONSTRAINT fk_ai_systems_department
        FOREIGN KEY (department_id) REFERENCES departments(department_id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS assessments (
    assessment_id BIGINT NOT NULL AUTO_INCREMENT,
    system_id BIGINT NOT NULL,
    department_id BIGINT NULL,
    assessment_title VARCHAR(255) NOT NULL,
    assessment_url VARCHAR(500) NOT NULL,
    publication_date DATE NULL,
    version_number VARCHAR(50) NULL,
    version_label VARCHAR(100) NULL,
    version_date DATE NULL,
    is_current_version BOOLEAN NOT NULL DEFAULT FALSE,
    supersedes_assessment_id BIGINT NULL,
    impact_level VARCHAR(50) NOT NULL,
    source_status VARCHAR(50) NOT NULL DEFAULT 'published',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (assessment_id),
    KEY idx_assessments_system (system_id),
    KEY idx_assessments_department (department_id),
    KEY idx_assessments_version (system_id, version_number, version_label),
    KEY idx_assessments_current (is_current_version),
    CONSTRAINT fk_assessments_system
        FOREIGN KEY (system_id) REFERENCES ai_systems(system_id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT,
    CONSTRAINT fk_assessments_department
        FOREIGN KEY (department_id) REFERENCES departments(department_id)
        ON UPDATE CASCADE
        ON DELETE SET NULL,
    CONSTRAINT fk_assessments_supersedes
        FOREIGN KEY (supersedes_assessment_id) REFERENCES assessments(assessment_id)
        ON UPDATE CASCADE
        ON DELETE SET NULL
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS safeguard_domains (
    domain_id BIGINT NOT NULL AUTO_INCREMENT,
    domain_code VARCHAR(100) NOT NULL,
    domain_name VARCHAR(150) NOT NULL,
    domain_definition TEXT NOT NULL,
    sort_order INT NOT NULL,
    PRIMARY KEY (domain_id),
    UNIQUE KEY uq_safeguard_domains_code (domain_code),
    UNIQUE KEY uq_safeguard_domains_name (domain_name)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS safeguard_evidence (
    evidence_id BIGINT NOT NULL AUTO_INCREMENT,
    assessment_id BIGINT NOT NULL,
    domain_id BIGINT NOT NULL,
    evidence_status VARCHAR(50) NOT NULL,
    evidence_quality TINYINT NOT NULL,
    uncertainty_flag BOOLEAN NOT NULL DEFAULT FALSE,
    uncertainty_note TEXT NULL,
    is_applicable BOOLEAN NOT NULL DEFAULT TRUE,
    applicability_note TEXT NULL,
    evidence_excerpt TEXT NULL,
    source_url VARCHAR(500) NULL,
    source_page_or_section VARCHAR(255) NULL,
    researcher_notes TEXT NULL,
    reviewed_by VARCHAR(255) NULL,
    reviewed_at TIMESTAMP NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (evidence_id),
    KEY idx_safeguard_evidence_assessment (assessment_id),
    KEY idx_safeguard_evidence_domain (domain_id),
    CONSTRAINT fk_safeguard_evidence_assessment
        FOREIGN KEY (assessment_id) REFERENCES assessments(assessment_id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT,
    CONSTRAINT fk_safeguard_evidence_domain
        FOREIGN KEY (domain_id) REFERENCES safeguard_domains(domain_id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
) ENGINE=InnoDB;
