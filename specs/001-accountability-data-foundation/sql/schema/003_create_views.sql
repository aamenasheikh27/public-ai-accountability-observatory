-- Analytical views for the Accountability Data Foundation.

CREATE OR REPLACE VIEW vw_system_accountability AS
SELECT
    s.system_id,
    s.system_name,
    s.system_type,
    d.department_name,
    a.assessment_id,
    a.assessment_title,
    a.impact_level,
    a.publication_date,
    a.is_current_version,
    COUNT(se.evidence_id) AS evidence_observations,
    AVG(CASE WHEN se.evidence_quality IS NOT NULL THEN se.evidence_quality ELSE 0 END) AS avg_evidence_quality,
    SUM(CASE WHEN se.evidence_status IN ('not_disclosed', 'unclear', 'unknown') THEN 1 ELSE 0 END) AS uncertain_or_missing_count
FROM ai_systems s
LEFT JOIN departments d ON d.department_id = s.department_id
LEFT JOIN assessments a ON a.system_id = s.system_id
LEFT JOIN safeguard_evidence se ON se.assessment_id = a.assessment_id
GROUP BY
    s.system_id,
    s.system_name,
    s.system_type,
    d.department_name,
    a.assessment_id,
    a.assessment_title,
    a.impact_level,
    a.publication_date,
    a.is_current_version;

CREATE OR REPLACE VIEW vw_high_impact_evidence_gaps AS
SELECT
    s.system_id,
    s.system_name,
    d.department_name,
    a.assessment_id,
    a.assessment_title,
    a.impact_level,
    sd.domain_name,
    COUNT(se.evidence_id) AS evidence_count,
    AVG(CASE WHEN se.evidence_quality IS NOT NULL THEN se.evidence_quality ELSE 0 END) AS avg_quality,
    SUM(CASE WHEN se.evidence_status IN ('not_disclosed', 'unclear', 'unknown') THEN 1 ELSE 0 END) AS gaps
FROM ai_systems s
JOIN departments d ON d.department_id = s.department_id
JOIN assessments a ON a.system_id = s.system_id
JOIN safeguard_evidence se ON se.assessment_id = a.assessment_id
JOIN safeguard_domains sd ON sd.domain_id = se.domain_id
WHERE a.impact_level IN ('3', '4', 'unknown')
GROUP BY
    s.system_id,
    s.system_name,
    d.department_name,
    a.assessment_id,
    a.assessment_title,
    a.impact_level,
    sd.domain_name;

CREATE OR REPLACE VIEW vw_safeguards_by_impact_level AS
SELECT
    a.impact_level,
    sd.domain_name,
    COUNT(se.evidence_id) AS observation_count,
    AVG(CASE WHEN se.evidence_quality IS NOT NULL THEN se.evidence_quality ELSE 0 END) AS avg_evidence_quality,
    SUM(CASE WHEN se.evidence_status = 'documented' THEN 1 ELSE 0 END) AS documented_count,
    SUM(CASE WHEN se.evidence_status = 'not_disclosed' THEN 1 ELSE 0 END) AS not_disclosed_count,
    SUM(CASE WHEN se.evidence_status = 'unclear' THEN 1 ELSE 0 END) AS unclear_count,
    SUM(CASE WHEN se.evidence_status = 'unknown' THEN 1 ELSE 0 END) AS unknown_count
FROM assessments a
LEFT JOIN safeguard_evidence se ON se.assessment_id = a.assessment_id
LEFT JOIN safeguard_domains sd ON sd.domain_id = se.domain_id
GROUP BY a.impact_level, sd.domain_name
ORDER BY a.impact_level, sd.sort_order;

CREATE OR REPLACE VIEW vw_uncertain_or_missing_disclosures AS
SELECT
    se.evidence_id,
    a.assessment_id,
    a.assessment_title,
    a.impact_level,
    sd.domain_name,
    se.evidence_status,
    se.evidence_quality,
    se.uncertainty_flag,
    se.uncertainty_note,
    se.is_applicable,
    se.applicability_note,
    se.source_url,
    se.source_page_or_section,
    se.evidence_excerpt
FROM safeguard_evidence se
JOIN assessments a ON a.assessment_id = se.assessment_id
JOIN safeguard_domains sd ON sd.domain_id = se.domain_id
WHERE se.evidence_status IN ('not_disclosed', 'unclear', 'unknown')
   OR se.uncertainty_flag = TRUE;
