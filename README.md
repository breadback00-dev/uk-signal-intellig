# UK Signal Intelligence Dashboard

Data engineering and analytics portfolio project that converts unstructured UK strategic-intelligence notes into reproducible datasets and an interactive Streamlit decision dashboard.

![UK Signal Intelligence Dashboard](docs/dashboard-screenshot.png)

## Portfolio Story

This project demonstrates how to transform markdown-based UK signal research into:

- validated structured data tables
- reproducible ETL-style build outputs
- an interactive dashboard with source traceability

It is designed to show the whole analytics workflow: source notes, schema rules, build pipeline, processed outputs, quality checks, and a dashboard for exploring geographic signals, clusters, patterns, source provenance, and multi-issue trends.

## Repository Structure

- `data/raw/`: curated seed datasets (`signals`, `clusters`, `sources`, `patterns`, `opportunities`)
- `data/processed/`: generated analytics outputs (CSV, optional Parquet, summary JSON)
- `pipeline/`: build and validation logic
- `dashboard/`: Streamlit app
- `tests/`: pipeline tests
- `docs/`: architecture and portfolio case-study docs

## Quickstart

1. Create and activate a virtual environment.
2. Install dependencies:
   - `pip install -r requirements.txt`
3. Build datasets:
   - `python -m pipeline.build`
4. Optional extraction from markdown issue file:
   - `python -m pipeline.ingest_issue --issues-glob ISSUE_[0-9][0-9][0-9].md --out data/processed/issue_extraction.json`
5. Run tests:
   - `python -m unittest discover -s tests`
6. Launch dashboard:
   - `streamlit run dashboard/app.py`

The pipeline currently builds 22 signals, 10 clusters, 6 patterns, 22 sources, and 8 UK regions from the included seed data.

### Optional one-command local runner (PowerShell)

- `.\tasks.ps1 -Task all`
- `.\tasks.ps1 -Task extract`

## Data Model

### `signals`

- `signal_id`
- `date`
- `location`
- `region`
- `signal_family`
- `sector`
- `description`
- `source_id`
- `evidence_level`
- `confidence`
- `time_horizon`
- `second_order_effect`
- `beneficiaries`
- `losers`
- `cluster_id`

### `clusters`

- `cluster_id`
- `issue_id`
- `title`
- `link_type`
- `summary`
- `deeper_shift`
- `opportunity`
- `disproof_condition`
- `driver_clarity`
- `evidence_quality`
- `geographic_coherence`
- `second_order_consistency`
- `actionability`
- `cluster_total`
- `confidence`

### `sources`

- `source_id`
- `title`
- `url`
- `publisher`
- `published_date`
- `source_type`
- `evidence_level`

### `patterns`

- `pattern_id`
- `title`
- `status`
- `time_horizon`
- `core_claim`
- `why_it_matters`
- `disproof_condition`
- `score`

### `opportunities`

- `opportunity_id`
- `issue_id`
- `title`
- `horizon`
- `action`
- `linked_pattern`
- `priority_rank`

## Validation Rules

The build pipeline enforces:

- required columns in every table
- required signal fields from taxonomy
- valid confidence values (`weak signal`, `emerging pattern`, `confirmed shift`)
- valid evidence levels (`level_1`, `level_2`, `level_3`)
- signal-to-source and signal-to-cluster integrity
- cluster score ranges

## Dashboard Views

- Overview
- Geography
- Cluster Explorer
- Pattern Library
- Source Provenance
- Multi-Issue Trends
- Data Quality

## Core Strategy Docs

- [MASTER_PROMPT.md](MASTER_PROMPT.md)
- [PRODUCT.md](PRODUCT.md)
- [MOAT_STRATEGY.md](MOAT_STRATEGY.md)
- [LINKING_FRAMEWORK.md](LINKING_FRAMEWORK.md)
- [UK_GEOSCOPE.md](UK_GEOSCOPE.md)
- [SIGNAL_TAXONOMY.md](SIGNAL_TAXONOMY.md)
- [SOURCE_MAP.md](SOURCE_MAP.md)
- [ISSUE_001.md](ISSUE_001.md)
- [ISSUE_002.md](ISSUE_002.md)
- [ISSUE_003.md](ISSUE_003.md)

## Launch And GTM Docs

- [LAUNCH_PLAN.md](LAUNCH_PLAN.md)
- [ISSUE_ARCHIVE.md](ISSUE_ARCHIVE.md)
- [PATTERN_LIBRARY.md](PATTERN_LIBRARY.md)
- [READER_FEEDBACK_LOG.md](READER_FEEDBACK_LOG.md)
- [PRODUCT_FRAMING_V2.md](PRODUCT_FRAMING_V2.md)
- [PAID_BETA_STRUCTURE.md](PAID_BETA_STRUCTURE.md)
- [LANDING_COPY.md](LANDING_COPY.md)
- [CUSTOMER_PIPELINE.md](CUSTOMER_PIPELINE.md)
- [LAUNCH_READY_CHECKLIST.md](LAUNCH_READY_CHECKLIST.md)
- [DASHBOARD_BLUEPRINT.md](DASHBOARD_BLUEPRINT.md)

## Portfolio Docs

- [ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [PORTFOLIO_CASE_STUDY.md](docs/PORTFOLIO_CASE_STUDY.md)
- [NEXT_STEPS.md](docs/NEXT_STEPS.md)
