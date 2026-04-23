from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

import pandas as pd

from pipeline.build import build_datasets
from pipeline.ingest_issue import extract_issue_metadata, extract_many


class PipelineBuildTests(unittest.TestCase):
    def test_build_datasets_writes_outputs_and_summary(self) -> None:
        summary = build_datasets()
        self.assertGreaterEqual(summary["total_signals"], 1)
        self.assertGreaterEqual(summary["total_clusters"], 1)

        processed = Path("data") / "processed"
        required_outputs = [
            processed / "signals.csv",
            processed / "clusters.csv",
            processed / "sources.csv",
            processed / "patterns.csv",
            processed / "opportunities.csv",
            processed / "summary_metrics.json",
            processed / "quality_report.json",
            processed / "issue_signal_counts.csv",
            processed / "monthly_signal_trend.csv",
        ]
        for output in required_outputs:
            self.assertTrue(output.exists(), f"Expected output missing: {output}")

    def test_invalid_confidence_fails_validation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp_path = Path(tmp_dir)
            raw_dir = tmp_path / "data" / "raw"
            raw_dir.mkdir(parents=True, exist_ok=True)

            source_data = json.loads((Path("data") / "raw" / "sources.json").read_text(encoding="utf-8"))
            cluster_data = json.loads((Path("data") / "raw" / "clusters.json").read_text(encoding="utf-8"))
            pattern_data = json.loads((Path("data") / "raw" / "patterns.json").read_text(encoding="utf-8"))
            opportunity_data = json.loads((Path("data") / "raw" / "opportunities.json").read_text(encoding="utf-8"))
            signal_data = json.loads((Path("data") / "raw" / "signals.json").read_text(encoding="utf-8"))

            signal_data[0]["confidence"] = "unknown_state"

            (raw_dir / "sources.json").write_text(json.dumps(source_data), encoding="utf-8")
            (raw_dir / "clusters.json").write_text(json.dumps(cluster_data), encoding="utf-8")
            (raw_dir / "patterns.json").write_text(json.dumps(pattern_data), encoding="utf-8")
            (raw_dir / "opportunities.json").write_text(json.dumps(opportunity_data), encoding="utf-8")
            (raw_dir / "signals.json").write_text(json.dumps(signal_data), encoding="utf-8")

            with self.assertRaises(ValueError):
                build_datasets(base_dir=tmp_path)

    def test_signal_source_link_integrity(self) -> None:
        build_datasets()
        signals = pd.read_csv(Path("data") / "processed" / "signals.csv")
        sources = pd.read_csv(Path("data") / "processed" / "sources.csv")
        missing_sources = set(signals["source_id"]) - set(sources["source_id"])
        self.assertEqual(missing_sources, set())

    def test_quality_report_contains_expected_sections(self) -> None:
        build_datasets()
        quality = json.loads((Path("data") / "processed" / "quality_report.json").read_text(encoding="utf-8"))
        self.assertIn("null_check", quality)
        self.assertIn("uniqueness_check", quality)
        self.assertIn("distribution_check", quality)

    def test_issue_extraction_returns_clusters_and_sources(self) -> None:
        payload = extract_issue_metadata(Path("ISSUE_001.md"))
        self.assertEqual(payload["issue_id"], "Issue 001")
        self.assertGreaterEqual(payload["cluster_count"], 4)
        self.assertGreaterEqual(payload["source_count"], 10)

    def test_multi_issue_extraction_returns_two_issues(self) -> None:
        payload = extract_many([Path("ISSUE_001.md"), Path("ISSUE_002.md")])
        self.assertEqual(payload["issue_count"], 2)
        self.assertGreaterEqual(payload["source_count"], 16)


if __name__ == "__main__":
    unittest.main()
