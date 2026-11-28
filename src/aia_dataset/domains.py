"""Canonical safeguard domain definitions and evidence status values."""

from __future__ import annotations

DOMAINS = (
    ("human_oversight", "Human oversight", "Human review, intervention, sign-off, or authority over decisions or actions."),
    ("explanation", "Explanation", "Explanation or communication of reasoning or process to affected people or operators."),
    ("appeal_or_recourse", "Appeal / recourse", "Complaint handling, review, correction, challenge, reconsideration, or redress."),
    ("bias_or_performance_testing", "Bias and performance testing", "Fairness, discrimination, accuracy, disparate-impact, or performance-testing procedures."),
    ("monitoring", "Monitoring", "Post-deployment monitoring, audit review, performance tracking, or review over time."),
    ("privacy_or_data_governance", "Privacy / data governance", "Personal-data, access, retention, security, minimization, and data-governance safeguards."),
    ("consultation", "Consultation", "Stakeholder engagement, public consultation, affected-community input, or advisory processes."),
    ("peer_review", "Peer review", "Independent expert review, challenge, validation, or governance review by qualified peers."),
)

DOMAIN_CODES = tuple(item[0] for item in DOMAINS)
EVIDENCE_STATUSES = ("documented", "absent", "not_disclosed", "unclear", "unknown", "not_applicable")
