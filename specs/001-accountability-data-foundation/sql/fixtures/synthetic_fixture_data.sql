-- Synthetic testing fixture data only; no real Canadian AIA research data.

INSERT INTO departments (department_name, department_short_name, department_url)
VALUES
    ('Department of Justice', 'DOJ', 'https://example.gov/justice'),
    ('Ministry of Public Services', 'MPS', 'https://example.gov/public-services'),
    ('Canadian Digital Services', 'CDS', 'https://example.gov/digital-services')
ON DUPLICATE KEY UPDATE department_name = VALUES(department_name);

INSERT INTO ai_systems (department_id, system_name, system_description, system_type, is_ai_supported)
VALUES
    (1, 'Case Prioritization Tool', 'Decision support for triage and case routing.', 'Decision support', TRUE),
    (2, 'Document Review Assistant', 'AI-assisted review of public submissions.', 'Document analysis', TRUE),
    (3, 'Citizen Service Chatbot', 'AI-supported chatbot for service queries.', 'Chatbot', TRUE),
    (3, 'Permit Risk Screen', 'Risk screening tool for permit processing.', 'Risk assessment', TRUE)
ON DUPLICATE KEY UPDATE system_name = VALUES(system_name);

INSERT INTO assessments (system_id, department_id, assessment_title, assessment_url, publication_date, version_number, version_label, version_date, is_current_version, supersedes_assessment_id, impact_level, source_status)
VALUES
    (1, 1, 'AIA 2024: Case Prioritization Tool', 'https://example.gov/aia/case-prioritization-2024', '2024-03-15', '1.0', 'Initial publication', '2024-03-15', FALSE, NULL, '2', 'published'),
    (1, 1, 'AIA 2025: Case Prioritization Tool', 'https://example.gov/aia/case-prioritization-2025', '2025-01-10', '2.0', 'Updated assessment', '2025-01-10', TRUE, 1, '3', 'published'),
    (2, 2, 'AIA 2024: Document Review Assistant', 'https://example.gov/aia/document-review-2024', '2024-02-20', '1.0', 'Initial publication', '2024-02-20', TRUE, NULL, '4', 'published'),
    (3, 3, 'AIA 2024: Citizen Service Chatbot', 'https://example.gov/aia/chatbot-2024', '2024-06-12', '1.0', 'Initial publication', '2024-06-12', TRUE, NULL, '1', 'published')
ON DUPLICATE KEY UPDATE assessment_title = VALUES(assessment_title);

INSERT INTO safeguard_domains (domain_id, domain_code, domain_name, domain_definition, sort_order)
VALUES
    (1, 'human_oversight', 'Human oversight', 'Human review or sign-off over decisions.', 1),
    (2, 'explanation', 'Explanation', 'Explanation of decision logic or process.', 2),
    (3, 'appeal_or_recourse', 'Appeal / recourse', 'Review and challenge or complaint mechanisms.', 3),
    (4, 'bias_or_performance_testing', 'Bias and performance testing', 'Testing for bias and accuracy drift.', 4),
    (5, 'monitoring', 'Monitoring', 'Ongoing monitoring and review of system performance.', 5),
    (6, 'privacy_or_data_governance', 'Privacy / data governance', 'Data protection and governance controls.', 6),
    (7, 'consultation', 'Consultation', 'Stakeholder consultation and input.', 7),
    (8, 'peer_review', 'Peer review', 'Independent expert review or validation.', 8)
ON DUPLICATE KEY UPDATE domain_name = VALUES(domain_name);

INSERT INTO safeguard_evidence (assessment_id, domain_id, evidence_status, evidence_quality, uncertainty_flag, uncertainty_note, is_applicable, applicability_note, evidence_excerpt, source_url, source_page_or_section, researcher_notes, reviewed_by, reviewed_at)
VALUES
    (1, 1, 'documented', 2, FALSE, NULL, TRUE, 'Human review is explicitly described.', 'Human reviewers approve decisions before release.', 'https://example.gov/aia/case-prioritization-2024', 'Section 4.1', 'Strong direct evidence.', 'analyst_a', '2026-08-17 10:00:00'),
    (1, 3, 'unclear', 1, TRUE, 'Appeal process wording is vague and lacks procedure details.', TRUE, 'This is relevant to the decision context.', 'A review process may be available if needed.', 'https://example.gov/aia/case-prioritization-2024', 'Section 5.3', 'Appeal language is ambiguous.', 'analyst_b', '2026-08-17 10:15:00'),
    (2, 2, 'not_disclosed', 0, FALSE, NULL, TRUE, 'Explanation is a general governance concern.', NULL, NULL, NULL, 'No explanation text was found in the assessment.', 'analyst_c', '2026-08-17 10:30:00'),
    (2, 5, 'absent', 0, FALSE, NULL, TRUE, 'Monitoring is explicitly stated as unavailable.', 'Monitoring is not currently in place for this tool.', 'https://example.gov/aia/case-prioritization-2025', 'Section 7.2', 'Explicit negative claim.', 'analyst_d', '2026-08-17 10:45:00'),
    (3, 6, 'documented', 1, FALSE, NULL, TRUE, 'Privacy controls are described but not deeply operationalized.', 'Access is limited and retained only for the required period.', 'https://example.gov/aia/document-review-2024', 'Section 6.1', 'Privacy detail is present but limited.', 'analyst_e', '2026-08-17 11:00:00'),
    (4, 1, 'not_applicable', 0, FALSE, NULL, FALSE, 'This system does not make high-stakes decisions.', 'No human review is required because the tool is advisory only.', 'https://example.gov/aia/chatbot-2024', 'Section 2.2', 'Not applicable by design.', 'analyst_f', '2026-08-17 11:15:00')
ON DUPLICATE KEY UPDATE evidence_excerpt = VALUES(evidence_excerpt);
