-- Provenance and source-evidence validation checks.
USE public_ai_accountability;

SELECT *
FROM safeguard_evidence
WHERE evidence_status IN ('documented', 'absent', 'unclear', 'unknown', 'not_applicable')
  AND (
      source_url IS NULL
      OR source_page_or_section IS NULL
      OR evidence_excerpt IS NULL
      OR TRIM(COALESCE(evidence_excerpt, '')) = ''
  );

SELECT *
FROM safeguard_evidence
WHERE evidence_status = 'not_disclosed'
  AND (
      source_url IS NOT NULL
      OR source_page_or_section IS NOT NULL
      OR evidence_excerpt IS NOT NULL
  );
