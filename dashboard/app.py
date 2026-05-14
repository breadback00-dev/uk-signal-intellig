from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"


def _load_table(name: str) -> pd.DataFrame:
    csv_path = PROCESSED / f"{name}.csv"
    if not csv_path.exists():
        st.error("Processed data not found. Run `python -m pipeline.build` first.")
        st.stop()
    return pd.read_csv(csv_path)


def _load_summary() -> dict:
    summary_path = PROCESSED / "summary_metrics.json"
    if not summary_path.exists():
        return {}
    return json.loads(summary_path.read_text(encoding="utf-8"))


def _load_quality() -> dict:
    quality_path = PROCESSED / "quality_report.json"
    if not quality_path.exists():
        return {}
    return json.loads(quality_path.read_text(encoding="utf-8"))


def _apply_style() -> None:
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;600;700&display=swap');
        html, body, [class*="css"] { font-family: 'Space Grotesk', sans-serif; }
        .stApp {
            background:
                radial-gradient(circle at 10% 20%, rgba(255, 196, 126, 0.15), transparent 30%),
                radial-gradient(circle at 80% 10%, rgba(120, 191, 255, 0.18), transparent 30%),
                linear-gradient(180deg, #f5f7fb 0%, #eef2f7 100%);
        }
        .dashboard-card {
            padding: 1rem;
            border-radius: 14px;
            background: white;
            border: 1px solid #d7dfeb;
            box-shadow: 0 6px 16px rgba(19, 39, 66, 0.08);
        }
        .dashboard-title {
            font-size: 2.1rem;
            font-weight: 700;
            letter-spacing: -0.03rem;
            color: #15243d;
        }
        .dashboard-subtitle {
            color: #345072;
            margin-bottom: 1rem;
        }
        div[data-testid="stMetric"] {
            background: rgba(255, 255, 255, 0.92);
            border: 1px solid #d7dfeb;
            border-radius: 12px;
            padding: 0.85rem 1rem;
            box-shadow: 0 4px 12px rgba(19, 39, 66, 0.07);
        }
        div[data-testid="stMetricLabel"] p {
            color: #345072;
            font-weight: 700;
        }
        div[data-testid="stMetricValue"] {
            color: #15243d;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def main() -> None:
    st.set_page_config(
        page_title="UK Signal Intelligence Dashboard",
        page_icon=":bar_chart:",
        layout="wide",
    )
    _apply_style()

    signals = _load_table("signals")
    clusters = _load_table("clusters")
    sources = _load_table("sources")
    patterns = _load_table("patterns")
    opportunities = _load_table("opportunities")
    issue_signal_counts = _load_table("issue_signal_counts")
    monthly_signal_trend = _load_table("monthly_signal_trend")
    summary = _load_summary()
    quality = _load_quality()
    signal_issue = signals.merge(clusters[["cluster_id", "issue_id"]], on="cluster_id", how="left")

    st.markdown('<div class="dashboard-title">UK Signal Intelligence Dashboard</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="dashboard-subtitle">Data engineering portfolio demo: from curated intelligence to reproducible analytics.</div>',
        unsafe_allow_html=True,
    )

    st.sidebar.header("Filters")
    selected_regions = st.sidebar.multiselect(
        "Region",
        sorted(signals["region"].unique()),
        default=sorted(signals["region"].unique()),
    )
    selected_families = st.sidebar.multiselect(
        "Signal Family",
        sorted(signals["signal_family"].unique()),
        default=sorted(signals["signal_family"].unique()),
    )
    selected_confidence = st.sidebar.multiselect(
        "Confidence",
        sorted(signals["confidence"].unique()),
        default=sorted(signals["confidence"].unique()),
    )
    selected_evidence = st.sidebar.multiselect(
        "Evidence Level",
        sorted(signals["evidence_level"].unique()),
        default=sorted(signals["evidence_level"].unique()),
    )
    selected_issues = st.sidebar.multiselect(
        "Issue",
        sorted(signal_issue["issue_id"].dropna().unique()),
        default=sorted(signal_issue["issue_id"].dropna().unique()),
    )

    filtered_signals = signal_issue[
        signal_issue["region"].isin(selected_regions)
        & signal_issue["signal_family"].isin(selected_families)
        & signal_issue["confidence"].isin(selected_confidence)
        & signal_issue["evidence_level"].isin(selected_evidence)
        & signal_issue["issue_id"].isin(selected_issues)
    ]

    tab_overview, tab_geo, tab_clusters, tab_patterns, tab_sources, tab_trends, tab_quality = st.tabs(
        [
            "Overview",
            "Geography",
            "Cluster Explorer",
            "Pattern Library",
            "Source Provenance",
            "Multi-Issue Trends",
            "Data Quality",
        ]
    )

    with tab_overview:
        c1, c2, c3, c4, c5 = st.columns(5)
        c1.metric("Signals", int(summary.get("total_signals", len(signals))))
        c2.metric("Clusters", int(summary.get("total_clusters", len(clusters))))
        c3.metric("Patterns", int(summary.get("total_patterns", len(patterns))))
        c4.metric("Regions", int(summary.get("unique_regions", signals["region"].nunique())))
        c5.metric("Sources", int(sources["source_id"].nunique()))

        left, right = st.columns(2)
        with left:
            confidence_counts = filtered_signals["confidence"].value_counts().reset_index()
            confidence_counts.columns = ["confidence", "count"]
            fig_conf = px.bar(
                confidence_counts,
                x="confidence",
                y="count",
                color="confidence",
                title="Confidence Mix",
                color_discrete_sequence=px.colors.qualitative.Bold,
            )
            st.plotly_chart(fig_conf, use_container_width=True)

        with right:
            evidence_counts = filtered_signals["evidence_level"].value_counts().reset_index()
            evidence_counts.columns = ["evidence_level", "count"]
            fig_ev = px.pie(
                evidence_counts,
                names="evidence_level",
                values="count",
                title="Evidence Quality Mix",
                color_discrete_sequence=px.colors.sequential.Blues_r,
            )
            st.plotly_chart(fig_ev, use_container_width=True)

        st.subheader("Prioritized Opportunities")
        st.dataframe(
            opportunities.sort_values("priority_rank"),
            use_container_width=True,
            hide_index=True,
        )

    with tab_geo:
        geo_counts = filtered_signals.groupby(["region", "location"]).size().reset_index(name="signal_count")
        fig_geo = px.sunburst(
            geo_counts,
            path=["region", "location"],
            values="signal_count",
            title="Signal Distribution by Region and Location",
            color="signal_count",
            color_continuous_scale="Oranges",
        )
        st.plotly_chart(fig_geo, use_container_width=True)

        fig_region = px.bar(
            geo_counts.groupby("region", as_index=False)["signal_count"].sum().sort_values("signal_count", ascending=False),
            x="region",
            y="signal_count",
            title="Signals by Region",
            color="signal_count",
            color_continuous_scale="Tealgrn",
        )
        st.plotly_chart(fig_region, use_container_width=True)

    with tab_clusters:
        merged = filtered_signals.merge(
            clusters[
                [
                    "cluster_id",
                    "title",
                    "opportunity",
                    "disproof_condition",
                    "confidence",
                    "cluster_total",
                ]
            ],
            on="cluster_id",
            how="left",
            suffixes=("_signal", "_cluster"),
        )
        cluster_view = (
            merged.groupby(
                ["cluster_id", "title", "confidence_cluster", "cluster_total", "opportunity", "disproof_condition"],
                dropna=False,
            )
            .agg(signal_count=("signal_id", "count"), linked_regions=("region", "nunique"))
            .reset_index()
            .sort_values(["cluster_total", "signal_count"], ascending=False)
        )
        cluster_view = cluster_view.rename(columns={"confidence_cluster": "confidence"})
        st.dataframe(cluster_view, use_container_width=True, hide_index=True)

        fig_cluster = px.scatter(
            cluster_view,
            x="cluster_total",
            y="signal_count",
            size="linked_regions",
            color="confidence",
            hover_name="title",
            title="Cluster Strength vs Signal Volume",
            color_discrete_sequence=px.colors.qualitative.Safe,
        )
        st.plotly_chart(fig_cluster, use_container_width=True)

    with tab_patterns:
        fig_pattern = px.bar(
            patterns.sort_values("score", ascending=False),
            x="title",
            y="score",
            color="status",
            title="Pattern Priority Scores",
            color_discrete_sequence=px.colors.qualitative.Vivid,
        )
        st.plotly_chart(fig_pattern, use_container_width=True)
        st.dataframe(patterns.sort_values("score", ascending=False), use_container_width=True, hide_index=True)

    with tab_sources:
        source_usage = filtered_signals.groupby("source_id").size().reset_index(name="linked_signals")
        sources_with_usage = sources.merge(source_usage, on="source_id", how="left").fillna({"linked_signals": 0})
        sources_with_usage["linked_signals"] = sources_with_usage["linked_signals"].astype(int)
        st.dataframe(
            sources_with_usage.sort_values("linked_signals", ascending=False),
            use_container_width=True,
            hide_index=True,
            column_config={"url": st.column_config.LinkColumn("Source URL")},
        )

    with tab_trends:
        trend_issue_filtered = issue_signal_counts[issue_signal_counts["issue_id"].isin(selected_issues)]
        month_filtered = monthly_signal_trend[monthly_signal_trend["issue_id"].isin(selected_issues)]
        month_filtered = month_filtered[month_filtered["month"] != "NaT"]
        trend_issue_filtered = trend_issue_filtered.sort_values("issue_id")

        st.subheader("Trend Narrative")
        if len(trend_issue_filtered) >= 2:
            prev_row = trend_issue_filtered.iloc[-2]
            latest_row = trend_issue_filtered.iloc[-1]

            signal_delta = int(latest_row["signal_count"] - prev_row["signal_count"])
            region_delta = int(latest_row["region_count"] - prev_row["region_count"])

            prev_signals = filtered_signals[filtered_signals["issue_id"] == prev_row["issue_id"]]
            latest_signals = filtered_signals[filtered_signals["issue_id"] == latest_row["issue_id"]]
            if latest_signals.empty:
                top_family = "no dominant family (filters removed all rows)"
            else:
                top_family = latest_signals["signal_family"].value_counts().idxmax()

            prev_confirmed = int((prev_signals["confidence"] == "confirmed shift").sum())
            latest_confirmed = int((latest_signals["confidence"] == "confirmed shift").sum())
            confirmed_delta = latest_confirmed - prev_confirmed

            prev_emerging = int((prev_signals["confidence"] == "emerging pattern").sum())
            latest_emerging = int((latest_signals["confidence"] == "emerging pattern").sum())
            emerging_delta = latest_emerging - prev_emerging

            narrative = (
                f"Latest issue **{latest_row['issue_id']}** vs previous **{prev_row['issue_id']}**: "
                f"signal volume changed by **{signal_delta:+d}** ({int(prev_row['signal_count'])} -> {int(latest_row['signal_count'])}), "
                f"region coverage changed by **{region_delta:+d}** ({int(prev_row['region_count'])} -> {int(latest_row['region_count'])}), "
                f"and the dominant signal family in the latest issue is **{top_family}**. "
                f"Confidence mix shift: confirmed signals **{confirmed_delta:+d}** ({prev_confirmed} -> {latest_confirmed}) "
                f"and emerging signals **{emerging_delta:+d}** ({prev_emerging} -> {latest_emerging})."
            )
            st.markdown(
                f"""
                <div class="dashboard-card">
                {narrative}
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            st.info("Add at least two issues (or broaden filters) to generate a trend narrative.")

        left, right = st.columns(2)
        with left:
            fig_issue = px.bar(
                trend_issue_filtered.sort_values("issue_id"),
                x="issue_id",
                y="signal_count",
                color="issue_id",
                title="Signals Per Issue",
                color_discrete_sequence=px.colors.qualitative.Set2,
            )
            st.plotly_chart(fig_issue, use_container_width=True)

        with right:
            fig_issue_region = px.bar(
                trend_issue_filtered.sort_values("issue_id"),
                x="issue_id",
                y="region_count",
                color="issue_id",
                title="Region Coverage Per Issue",
                color_discrete_sequence=px.colors.qualitative.Pastel,
            )
            st.plotly_chart(fig_issue_region, use_container_width=True)

        fig_monthly = px.line(
            month_filtered.sort_values("month"),
            x="month",
            y="signal_count",
            color="issue_id",
            markers=True,
            title="Monthly Signal Trend by Issue",
            color_discrete_sequence=px.colors.qualitative.Prism,
        )
        st.plotly_chart(fig_monthly, use_container_width=True)

    with tab_quality:
        st.subheader("Pipeline Data Quality Report")
        if not quality:
            st.info("No quality report found yet. Re-run `python -m pipeline.build`.")
        else:
            c1, c2, c3 = st.columns(3)
            c1.metric("Signal Null Cells", quality["null_check"]["signals_null_cells"])
            c2.metric("Cluster Null Cells", quality["null_check"]["clusters_null_cells"])
            c3.metric("Source Null Cells", quality["null_check"]["sources_null_cells"])

            st.markdown("### Uniqueness Checks")
            st.json(quality["uniqueness_check"])

            st.markdown("### Distribution Checks")
            st.json(quality["distribution_check"])


if __name__ == "__main__":
    main()
