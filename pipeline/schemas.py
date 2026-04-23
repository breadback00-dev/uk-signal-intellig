"""Schema and validation constants for curated intelligence datasets."""

from __future__ import annotations

SIGNAL_COLUMNS = [
    "signal_id",
    "date",
    "location",
    "region",
    "signal_family",
    "sector",
    "description",
    "source_id",
    "evidence_level",
    "confidence",
    "time_horizon",
    "second_order_effect",
    "beneficiaries",
    "losers",
    "cluster_id",
]

CLUSTER_COLUMNS = [
    "cluster_id",
    "issue_id",
    "title",
    "link_type",
    "summary",
    "deeper_shift",
    "opportunity",
    "disproof_condition",
    "driver_clarity",
    "evidence_quality",
    "geographic_coherence",
    "second_order_consistency",
    "actionability",
    "cluster_total",
    "confidence",
]

SOURCE_COLUMNS = [
    "source_id",
    "title",
    "url",
    "publisher",
    "published_date",
    "source_type",
    "evidence_level",
]

PATTERN_COLUMNS = [
    "pattern_id",
    "title",
    "status",
    "time_horizon",
    "core_claim",
    "why_it_matters",
    "disproof_condition",
    "score",
]

OPPORTUNITY_COLUMNS = [
    "opportunity_id",
    "issue_id",
    "title",
    "horizon",
    "action",
    "linked_pattern",
    "priority_rank",
]

ALLOWED_CONFIDENCE = {"weak signal", "emerging pattern", "confirmed shift"}
ALLOWED_EVIDENCE = {"level_1", "level_2", "level_3"}
