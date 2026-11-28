-- Reference data and lookup constraints for the Accountability Data Foundation.

CREATE TABLE IF NOT EXISTS impact_levels (
    impact_level VARCHAR(50) NOT NULL,
    impact_label VARCHAR(100) NOT NULL,
    sort_order INT NOT NULL,
    description TEXT NULL,
    PRIMARY KEY (impact_level)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS evidence_statuses (
    evidence_status VARCHAR(50) NOT NULL,
    status_label VARCHAR(100) NOT NULL,
    description TEXT NOT NULL,
    PRIMARY KEY (evidence_status)
) ENGINE=InnoDB;

INSERT INTO impact_levels (impact_level, impact_label, sort_order, description)
VALUES
    ('1', 'Low impact', 1, 'Low documented impact classification in the published assessment record.'),
    ('2', 'Moderate impact', 2, 'Moderate published impact classification.'),
    ('3', 'High impact', 3, 'High published impact classification.'),
    ('4', 'Very high impact', 4, 'Very high published impact classification.'),
    ('unknown', 'Unknown', 5, 'Impact level unavailable or contested in the public record.')
ON DUPLICATE KEY UPDATE
    impact_label = VALUES(impact_label),
    sort_order = VALUES(sort_order),
    description = VALUES(description);

INSERT INTO evidence_statuses (evidence_status, status_label, description)
VALUES
    ('documented', 'Documented', 'The assessment explicitly documents the safeguard in a reviewable way.'),
    ('absent', 'Absent', 'The assessment explicitly states the safeguard is not present or unavailable.'),
    ('not_disclosed', 'Not disclosed', 'The safeguard is not mentioned in the published assessment.'),
    ('unclear', 'Unclear', 'The text references the safeguard in an ambiguous or incomplete way.'),
    ('unknown', 'Unknown', 'The status cannot be determined from the available evidence.'),
    ('not_applicable', 'Not applicable', 'The safeguard is not relevant to this system or deployment context.')
ON DUPLICATE KEY UPDATE
    status_label = VALUES(status_label),
    description = VALUES(description);

INSERT INTO safeguard_domains (domain_id, domain_code, domain_name, domain_definition, sort_order)
VALUES
    (1, 'human_oversight', 'Human oversight', 'Direct human review, intervention, sign-off, or authority over decisions or actions.', 1),
    (2, 'explanation', 'Explanation', 'Understandable reasoning, explanation, or process communication to affected persons or operators.', 2),
    (3, 'appeal_or_recourse', 'Appeal / recourse', 'Complaint handling, review, correction, challenge, reconsideration, or redress.', 3),
    (4, 'bias_or_performance_testing', 'Bias and performance testing', 'Discrimination, fairness, accuracy, disparate impact, or performance-testing procedures.', 4),
    (5, 'monitoring', 'Monitoring', 'Post-deployment monitoring, audit review, performance tracking, or review over time.', 5),
    (6, 'privacy_or_data_governance', 'Privacy / data governance', 'Data minimization, access control, retention, security, purpose limitation, and personal information safeguards.', 6),
    (7, 'consultation', 'Consultation', 'Stakeholder engagement, public consultation, affected-community input, or advisory processes.', 7),
    (8, 'peer_review', 'Peer review', 'Independent expert review, challenge, validation, or governance review by qualified peers.', 8)
ON DUPLICATE KEY UPDATE
    domain_code = VALUES(domain_code),
    domain_name = VALUES(domain_name),
    domain_definition = VALUES(domain_definition),
    sort_order = VALUES(sort_order);

ALTER TABLE assessments
    ADD CONSTRAINT fk_assessments_impact_level
    FOREIGN KEY (impact_level) REFERENCES impact_levels(impact_level)
    ON UPDATE CASCADE
    ON DELETE RESTRICT;

ALTER TABLE safeguard_evidence
    ADD CONSTRAINT fk_safeguard_evidence_status
    FOREIGN KEY (evidence_status) REFERENCES evidence_statuses(evidence_status)
    ON UPDATE CASCADE
    ON DELETE RESTRICT;
