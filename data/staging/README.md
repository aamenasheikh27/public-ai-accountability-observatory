# AIA Dataset Staging

Files in this directory are working material, not verified research data. All rows and derived text must retain their stable `source_id` and remain traceable to an unchanged original under `data/raw/aia_reports/`.

Automated extraction may produce objective metadata candidates only. Staging data must be checked against the original by a researcher. Governance meaning, evidence status, evidence quality, uncertainty, applicability, and verification state are human research judgments; no row becomes eligible for import by passing structural validation alone.

Do not edit raw files to improve extraction. Record unavailable information and extraction failures explicitly. Keep generated extraction artifacts in `extraction/`.
