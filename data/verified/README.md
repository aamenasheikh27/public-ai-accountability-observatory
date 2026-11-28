# Verified AIA Dataset Releases

This directory contains immutable, validated research releases only. A release must have documented researcher methodology/provenance self-review, human-verified metadata and governance observations, and the required second-researcher sample review before promotion.

Each release is linked to the raw source hashes, schema/tool versions, validation result, reviewer attribution, and output hashes in its verification manifest. Corrections produce a new release; do not edit a frozen release in place.

Only a named, validated verified release may be prepared for or loaded into MySQL. The import must be transactional. Staging or unverified records are never importable.
