"""Build validated analytics tables from curated raw data."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd

from pipeline.schemas import (
    ALLOWED_CONFIDENCE,
    ALLOWED_EVIDENCE,
    CLUSTER_COLUMNS,
    OPPORTUNITY_COLUMNS,
    PATTERN_COLUMNS,
    SIGNAL_COLUMNS,
    SOURCE_COLUMNS,
)


def _load_table(path: Path, expected_columns: list[str]) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(f"Missing required raw file: {path}")
    records = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(records, list):
        raise ValueError(f"Raw table must be a list: {path}")

    df = pd.DataFrame(records)
    missing = [col for col in expected_columns if col not in df.columns]
    if missing:
        raise ValueError(f"{path.name} missing required columns: {missing}")
    return df[expected_columns].copy()


def _validate_signals(signals: pd.DataFrame, sources: pd.DataFrame, clusters: pd.DataFrame) -> None:
    if signals.empty:
        raise ValueError("signals dataset is empty")

    missing_sources = set(signals["source_id"]) - set(sources["source_id"])
    if missing_sources:
        raise ValueError(f"signals reference unknown sources: {sorted(missing_sources)}")

    missing_clusters = set(signals["cluster_id"]) - set(clusters["cluster_id"])
    if missing_clusters:
        raise ValueError(f"signals reference unknown clusters: {sorted(missing_clusters)}")

    bad_confidence = sorted(set(signals["confidence"]) - ALLOWED_CONFIDENCE)
    if bad_confidence:
        raise ValueError(f"signals have invalid confidence values: {bad_confidence}")

    bad_evidence = sorted(set(signals["evidence_level"]) - ALLOWED_EVIDENCE)
    if bad_evidence:
        raise ValueError(f"signals have invalid evidence levels: {bad_evidence}")

    required_signal_fields = [
        "date",
        "location",
        "signal_family",
        "source_id",
        "evidence_level",
        "confidence",
        "second_order_effect",
        "beneficiaries",
        "losers",
    ]
    for field in required_signal_fields:
        if signals[field].astype(str).str.strip().eq("").any():
            raise ValueError(f"signals contain blank values in required field: {field}")


def _validate_clusters(clusters: pd.DataFrame) -> None:
    score_columns = [
        "driver_clarity",
        "evidence_quality",
        "geographic_coherence",
        "second_order_consistency",
        "actionability",
    ]
    for col in score_columns:
        if not pd.api.types.is_numeric_dtype(clusters[col]):
            raise ValueError(f"cluster score column must be numeric: {col}")
        out_of_range = clusters[~clusters[col].between(0, 5)]
        if not out_of_range.empty:
            raise ValueError(f"cluster score out of 0-5 range in column: {col}")

    if not pd.api.types.is_numeric_dtype(clusters["cluster_total"]):
        raise ValueError("cluster_total must be numeric")

    out_of_range_total = clusters[~clusters["cluster_total"].between(0, 25)]
    if not out_of_range_total.empty:
        raise ValueError("cluster_total out of expected 0-25 range")

    bad_confidence = sorted(set(clusters["confidence"]) - ALLOWED_CONFIDENCE)
    if bad_confidence:
        raise ValueError(f"clusters have invalid confidence values: {bad_confidence}")


def _validate_sources(sources: pd.DataFrame) -> None:
    bad_evidence = sorted(set(sources["evidence_level"]) - ALLOWED_EVIDENCE)
    if bad_evidence:
        raise ValueError(f"sources have invalid evidence levels: {bad_evidence}")

    missing_urls = sources["url"].astype(str).str.startswith(("http://", "https://")) == False
    if missing_urls.any():
        raise ValueError("sources contain invalid or missing URLs")


def _write_outputs(table_map: dict[str, pd.DataFrame], processed_dir: Path) -> None:
    processed_dir.mkdir(parents=True, exist_ok=True)
    for name, df in table_map.items():
        df.to_csv(processed_dir / f"{name}.csv", index=False)
        try:
            df.to_parquet(processed_dir / f"{name}.parquet", index=False)
        except Exception:
            # CSV remains the guaranteed artifact for environments without pyarrow.
            pass


def _build_summary(signals: pd.DataFrame, clusters: pd.DataFrame, patterns: pd.DataFrame) -> dict[str, Any]:
    return {
        "total_signals": int(len(signals)),
        "total_clusters": int(len(clusters)),
        "total_patterns": int(len(patterns)),
        "unique_regions": int(signals["region"].nunique()),
        "confidence_breakdown": signals["confidence"].value_counts().to_dict(),
        "evidence_breakdown": signals["evidence_level"].value_counts().to_dict(),
    }


def _build_quality_report(
    signals: pd.DataFrame, clusters: pd.DataFrame, sources: pd.DataFrame
) -> dict[str, Any]:
    signal_issue = signals.merge(clusters[["cluster_id", "issue_id"]], on="cluster_id", how="left")
    return {
        "null_check": {
            "signals_null_cells": int(signals.isnull().sum().sum()),
            "clusters_null_cells": int(clusters.isnull().sum().sum()),
            "sources_null_cells": int(sources.isnull().sum().sum()),
        },
        "uniqueness_check": {
            "signal_id_unique": bool(signals["signal_id"].is_unique),
            "cluster_id_unique": bool(clusters["cluster_id"].is_unique),
            "source_id_unique": bool(sources["source_id"].is_unique),
        },
        "distribution_check": {
            "signals_by_region": signals["region"].value_counts().to_dict(),
            "signals_by_family": signals["signal_family"].value_counts().to_dict(),
            "signals_by_confidence": signals["confidence"].value_counts().to_dict(),
            "signals_by_evidence": signals["evidence_level"].value_counts().to_dict(),
            "signals_by_issue": signal_issue["issue_id"].value_counts().to_dict(),
        },
    }


def _build_trend_outputs(signals: pd.DataFrame, clusters: pd.DataFrame) -> dict[str, pd.DataFrame]:
    signal_issue = signals.merge(clusters[["cluster_id", "issue_id"]], on="cluster_id", how="left")
    signal_issue["date"] = pd.to_datetime(signal_issue["date"], errors="coerce")
    signal_issue["month"] = signal_issue["date"].dt.to_period("M").astype(str)

    issue_signal_counts = (
        signal_issue.groupby("issue_id", as_index=False)
        .agg(signal_count=("signal_id", "count"), region_count=("region", "nunique"))
        .sort_values("issue_id")
    )
    monthly_signal_trend = (
        signal_issue.groupby(["month", "issue_id"], as_index=False)
        .agg(signal_count=("signal_id", "count"))
        .sort_values(["month", "issue_id"])
    )
    return {
        "issue_signal_counts": issue_signal_counts,
        "monthly_signal_trend": monthly_signal_trend,
    }


def build_datasets(base_dir: Path | None = None) -> dict[str, Any]:
    root = Path(base_dir) if base_dir else Path.cwd()
    raw_dir = root / "data" / "raw"
    processed_dir = root / "data" / "processed"

    signals = _load_table(raw_dir / "signals.json", SIGNAL_COLUMNS)
    clusters = _load_table(raw_dir / "clusters.json", CLUSTER_COLUMNS)
    sources = _load_table(raw_dir / "sources.json", SOURCE_COLUMNS)
    patterns = _load_table(raw_dir / "patterns.json", PATTERN_COLUMNS)
    opportunities = _load_table(raw_dir / "opportunities.json", OPPORTUNITY_COLUMNS)

    _validate_sources(sources)
    _validate_clusters(clusters)
    _validate_signals(signals, sources, clusters)

    tables = {
        "signals": signals,
        "clusters": clusters,
        "sources": sources,
        "patterns": patterns,
        "opportunities": opportunities,
    }
    _write_outputs(tables, processed_dir)

    summary = _build_summary(signals, clusters, patterns)
    (processed_dir / "summary_metrics.json").write_text(
        json.dumps(summary, indent=2),
        encoding="utf-8",
    )
    quality_report = _build_quality_report(signals, clusters, sources)
    (processed_dir / "quality_report.json").write_text(
        json.dumps(quality_report, indent=2),
        encoding="utf-8",
    )

    trend_outputs = _build_trend_outputs(signals, clusters)
    for name, trend_df in trend_outputs.items():
        trend_df.to_csv(processed_dir / f"{name}.csv", index=False)

    return summary


def main() -> None:
    summary = build_datasets()
    print("Build complete.")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
