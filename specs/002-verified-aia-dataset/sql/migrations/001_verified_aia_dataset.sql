-- Additive compatibility support for a verified AIA research release.
-- Apply to a Feature 001 database after checking for duplicate assessment/domain rows.
-- Existing views and aggregate queries are intentionally unchanged.

ALTER TABLE departments
    ADD COLUMN department_key VARCHAR(32) NULL,
    ADD UNIQUE KEY uq_departments_project_key (department_key);

ALTER TABLE ai_systems
    ADD COLUMN system_key VARCHAR(32) NULL,
    ADD UNIQUE KEY uq_ai_systems_project_key (system_key);

ALTER TABLE assessments
    ADD COLUMN assessment_key VARCHAR(32) NULL,
    ADD COLUMN update_date DATE NULL,
    ADD COLUMN assessment_score DECIMAL(12,4) NULL,
    ADD UNIQUE KEY uq_assessments_project_key (assessment_key);

ALTER TABLE safeguard_evidence
    MODIFY COLUMN evidence_quality TINYINT NULL,
    ADD COLUMN verification_status VARCHAR(32) NOT NULL DEFAULT 'pending',
    ADD UNIQUE KEY uq_safeguard_evidence_assessment_domain (assessment_id, domain_id);

CREATE TABLE aia_source_files (
    source_id VARCHAR(32) NOT NULL,
    official_source_id VARCHAR(255) NULL,
    official_source_id_unavailable_reason TEXT NULL,
    filename VARCHAR(500) NOT NULL,
    file_format VARCHAR(40) NOT NULL,
    official_url VARCHAR(1000) NULL,
    official_url_unavailable_reason TEXT NULL,
    department_name VARCHAR(255) NULL,
    assessment_title VARCHAR(500) NULL,
    raw_sha256 CHAR(64) NOT NULL,
    publication_date DATE NULL,
    update_date DATE NULL,
    version_label VARCHAR(255) NULL,
    disposition VARCHAR(40) NOT NULL,
    disposition_reason TEXT NULL,
    duplicate_of_source_id VARCHAR(32) NULL,
    assessment_key VARCHAR(32) NULL,
    notes TEXT NULL,
    PRIMARY KEY (source_id),
    UNIQUE KEY uq_aia_source_filename (filename),
    CONSTRAINT chk_aia_source_disposition CHECK
        (disposition IN ('included','duplicate_file','supplement','summary','non_assessment','excluded')),
    CONSTRAINT fk_aia_source_duplicate FOREIGN KEY (duplicate_of_source_id)
        REFERENCES aia_source_files(source_id) ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE aia_assessment_sources (
    assessment_id BIGINT NOT NULL,
    source_id VARCHAR(32) NOT NULL,
    is_primary_source BOOLEAN NOT NULL DEFAULT FALSE,
    PRIMARY KEY (assessment_id, source_id),
    CONSTRAINT fk_aia_assessment_sources_assessment FOREIGN KEY (assessment_id)
        REFERENCES assessments(assessment_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_aia_assessment_sources_source FOREIGN KEY (source_id)
        REFERENCES aia_source_files(source_id) ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE aia_assessment_context (
    assessment_id BIGINT NOT NULL,
    system_purpose TEXT NULL,
    decision_context TEXT NULL,
    affected_population TEXT NULL,
    personal_data_use TEXT NULL,
    human_involvement TEXT NULL,
    human_override_information TEXT NULL,
    PRIMARY KEY (assessment_id),
    CONSTRAINT fk_aia_assessment_context_assessment FOREIGN KEY (assessment_id)
        REFERENCES assessments(assessment_id) ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE aia_metadata_field_states (
    metadata_state_id BIGINT NOT NULL AUTO_INCREMENT,
    assessment_id BIGINT NOT NULL,
    source_id VARCHAR(32) NOT NULL,
    field_name VARCHAR(80) NOT NULL,
    information_status VARCHAR(32) NOT NULL,
    claimed_value TEXT NULL,
    source_location TEXT NULL,
    source_excerpt TEXT NULL,
    notes TEXT NULL,
    claim_hash CHAR(64) NOT NULL,
    PRIMARY KEY (metadata_state_id),
    UNIQUE KEY uq_aia_metadata_claim_hash (claim_hash),
    CONSTRAINT fk_aia_metadata_state_assessment FOREIGN KEY (assessment_id)
        REFERENCES assessments(assessment_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_aia_metadata_state_source FOREIGN KEY (source_id)
        REFERENCES aia_source_files(source_id) ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE aia_evidence_excerpts (
    excerpt_key VARCHAR(64) NOT NULL,
    evidence_id BIGINT NOT NULL,
    source_id VARCHAR(32) NOT NULL,
    source_url VARCHAR(1000) NULL,
    source_location TEXT NOT NULL,
    evidence_excerpt TEXT NOT NULL,
    excerpt_context TEXT NULL,
    PRIMARY KEY (excerpt_key),
    CONSTRAINT fk_aia_excerpt_evidence FOREIGN KEY (evidence_id)
        REFERENCES safeguard_evidence(evidence_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_aia_excerpt_source FOREIGN KEY (source_id)
        REFERENCES aia_source_files(source_id) ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE aia_import_releases (
    release_id VARCHAR(64) NOT NULL,
    release_sha256 CHAR(64) NOT NULL,
    imported_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    imported_by VARCHAR(255) NOT NULL,
    affected_ids_json JSON NOT NULL,
    PRIMARY KEY (release_id),
    UNIQUE KEY uq_aia_release_hash (release_sha256)
) ENGINE=InnoDB;
