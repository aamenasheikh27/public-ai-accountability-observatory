# MySQL Import

## Preparation

Apply the additive migration in `specs/002-verified-aia-dataset/sql/migrations/001_verified_aia_dataset.sql` to a development or disposable MySQL 8 database initialized with Feature 001. Review existing `safeguard_evidence` rows before adding the assessment/domain unique key. The migration preserves existing Feature 001 tables and aggregate queries; statistical analysis and dashboard work are outside Feature 002.

Run `aia-dataset prepare-mysql --release-dir <verified-release-directory>`. Preparation accepts only a frozen release with a passing verification manifest, validates the projection against `mysql-records.schema.json`, and writes deterministic `mysql-records.json` and `mysql-preparation-report.json`. Missing required Feature 001 values are reported and block preparation; no placeholder values are invented.

## Import

Configure `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_USER`, `MYSQL_PASSWORD`, and `MYSQL_DATABASE` in the local environment, never in the repository or release files. Then run:

```powershell
aia-dataset import-mysql --verified-dir data/verified --release <release_id> --imported-by <researcher-id> --transactional
```

The importer verifies the named release and prepared-record hash, uses stable project keys/upserts, checks foreign keys and row counts, records release hash and affected IDs, and commits the complete release in one transaction. Any error rolls back. Re-import of the same frozen release is idempotent; reusing a release ID with different content is rejected. Staging and unverified records are never accepted.

Feature 002 does not revise Feature 001 analytical views or perform any statistical analysis. Review the Feature 001 view definitions separately before interpreting NULL quality values in those pre-existing views.
