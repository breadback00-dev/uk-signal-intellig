# Portfolio Case Study

## Project

UK Signal Intelligence Dashboard

## Problem

Strategic intelligence was captured as narrative markdown documents. This made pattern detection and evidence comparison difficult to operationalize across regions, clusters, and time horizons.

## Objective

Build a Data Engineering-first workflow that:

- structures intelligence into reusable datasets
- validates quality with explicit rules
- powers decision-focused analytics in a dashboard

## What I Built

- Curated raw data model (`signals`, `clusters`, `sources`, `patterns`, `opportunities`)
- Reproducible build pipeline (`python -m pipeline.build`)
- Validation checks for schema completeness, domain constraints, and referential integrity
- Streamlit dashboard with five views:
  - overview
  - geography
  - cluster explorer
  - pattern library
  - source provenance

## Engineering Highlights

- Designed schema from unstructured strategic writing.
- Added strict data quality gates to prevent silent drift.
- Produced analytics outputs in CSV and Parquet-ready format.
- Connected provenance data directly to dashboard views.

## Analytics Outcomes

- Signals can be filtered by region, family, confidence, and evidence level.
- Clusters can be compared by strength, signal count, and linked regions.
- Patterns are scored and prioritized for action.
- Source traceability is transparent for each insight.

## Why This Is A Strong Portfolio Piece

- Demonstrates real data modeling under ambiguity.
- Shows practical ETL validation, not only visual output.
- Combines technical execution with strategy-facing product thinking.
- Is extensible to live ingestion and scheduled runs.
