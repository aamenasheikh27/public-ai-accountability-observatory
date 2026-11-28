-- Referential integrity and duplicate-handling checks.

SELECT
    a.assessment_title,
    a.assessment_url,
    a.version_number,
    a.version_label,
    COUNT(*) AS duplicate_rows,
    GROUP_CONCAT(a.assessment_id ORDER BY a.assessment_id) AS assessment_ids
FROM assessments a
GROUP BY
    a.assessment_url,
    a.assessment_title,
    a.version_number,
    a.version_label
HAVING COUNT(*) > 1;

SELECT
    se.evidence_id,
    se.assessment_id,
    se.domain_id
FROM safeguard_evidence se
LEFT JOIN assessments a ON a.assessment_id = se.assessment_id
WHERE a.assessment_id IS NULL;

SELECT
    s.system_id,
    s.system_name,
    d.department_id,
    d.department_name
FROM ai_systems s
LEFT JOIN departments d ON d.department_id = s.department_id
WHERE d.department_id IS NULL;

SELECT
    a.assessment_id,
    a.assessment_title,
    a.supersedes_assessment_id,
    b.assessment_id AS missing_parent_assessment
FROM assessments a
LEFT JOIN assessments b ON b.assessment_id = a.supersedes_assessment_id
WHERE a.supersedes_assessment_id IS NOT NULL
  AND b.assessment_id IS NULL;

SELECT
    a.assessment_id,
    a.assessment_title,
    a.is_current_version,
    a.version_number,
    a.version_label
FROM assessments a
WHERE a.is_current_version = TRUE
GROUP BY a.system_id
HAVING COUNT(*) > 1;
