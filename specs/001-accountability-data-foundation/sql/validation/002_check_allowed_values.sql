-- Allowed-value validation checks.

SELECT *
FROM assessments
WHERE impact_level NOT IN (SELECT impact_level FROM impact_levels);

SELECT *
FROM safeguard_evidence
WHERE evidence_status NOT IN (
    'documented',
    'absent',
    'not_disclosed',
    'unclear',
    'unknown',
    'not_applicable'
);

SELECT *
FROM safeguard_evidence
WHERE evidence_quality NOT IN (0, 1, 2);

SELECT *
FROM safeguard_evidence
WHERE is_applicable = FALSE
  AND evidence_status IN ('absent', 'not_disclosed');

SELECT *
FROM safeguard_evidence
WHERE evidence_status = 'not_applicable'
  AND is_applicable <> FALSE;

SELECT *
FROM safeguard_evidence
WHERE uncertainty_flag = TRUE
  AND evidence_quality IS NULL;
