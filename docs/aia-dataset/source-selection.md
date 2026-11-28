# Source Selection and Disposition

## Corpus boundary

The initial candidate corpus is the set of physical files already present in `data/raw/aia_reports/` (currently 13 PDFs and one DOCX). Do not discover, download, or scrape additional assessments for this feature. Every physical file remains in the source manifest, including a duplicate, summary, annex, supplement, unreadable file, or other non-assessment.

## Inclusion rule

Include each distinct official Canadian government Algorithmic Impact Assessment and each genuine published version represented in the collected files. A separate download of identical content is a duplicate file, not another assessment. A summary or collateral document is not a separate assessment unless it is itself a distinct official AIA/version. A revised official assessment gets a distinct `assessment_key` and a documented predecessor relationship.

Make file disposition and assessment identity separate research decisions. Use `included`, `duplicate_file`, `supplement`, `summary`, `non_assessment`, or `excluded` in a verified manifest. Every non-included disposition requires a reason. `pending_review` is permitted in staging only and blocks promotion.

## Identity and provenance

Assign one stable project `source_id` to each physical file; never derive it from a mutable filename or substitute an official ID. `official_source_id` is separate and nullable. Preserve filename, detected format, SHA-256, official URL or explicit unavailability reason, publication/update dates separately, version label, department/title where verifiable, assessment key when applicable, duplicate link, disposition, and notes.

Do not infer a URL, government identifier, date, title, department, or version from a filename. If a date cannot be verified, keep it NULL with a reason. If verifiable claims conflict for the same date field, retain every claim and locator and use the most recent verifiable date as canonical. Do not compare publication and update dates to one another.

## Source review failures

Keep unreadable or incomplete files in the manifest. Record the affected page/section and extraction limitation; do not treat unreadable content as a non-disclosure finding. Derived text must remain under staging and be checked against the unchanged source.
