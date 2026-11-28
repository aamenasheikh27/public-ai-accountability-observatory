# Verification Workflow

1. Review every source disposition and assessment/version identity; preserve source IDs and hashes.
2. Compare objective metadata candidates with the original. Record field states, locators, date claims, and any date resolution. Keep unverified candidates in staging.
3. Manually code exactly one observation per assessment version and domain. Attach source excerpts and locations or a reviewed scope for non-disclosure.
4. A human reviewer verifies each metadata record and every substantive observation against the original. Record attribution, timestamp, and correction state.
5. Complete a documented researcher self-review of methodology, evidence, and provenance in `data/staging/self_review.json`.
6. Complete the SC-006 second-researcher sample review and resolve all disagreements.
7. Run validation; correct staging rows and re-run it until there are no errors.
8. Promote to a new immutable release under `data/verified/releases/`. Promotion fails if any verification, self-review, provenance, or independent-review gate is incomplete.
9. Prepare the MySQL projection and inspect its deterministic report. Import only the named verified release transactionally.

Never edit a frozen release. Corrected data produces a new release with new hashes and retained review history.
