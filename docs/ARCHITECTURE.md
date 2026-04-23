# Architecture

## System Overview

This project transforms curated UK signal intelligence into analytics-ready tables and an interactive dashboard.

## Data Flow

1. Raw curated tables are stored in `data/raw/*.json`.
2. `python -m pipeline.build` loads, validates, and transforms these tables.
3. Validated outputs are written to `data/processed/*.csv` and optionally `*.parquet`.
4. `dashboard/app.py` reads processed outputs and renders interactive analytics views.

## Validation Gates

- Schema column checks for all tables.
- Signal-level required fields from taxonomy:
  - date, location, signal family, source, evidence level, confidence, second-order effect, beneficiaries, losers.
- Referential integrity:
  - every signal must map to a valid source and cluster.
- Domain constraints:
  - confidence in `weak signal|emerging pattern|confirmed shift`
  - evidence level in `level_1|level_2|level_3`
- Cluster score checks:
  - component scores in 0 to 5
  - total score in 0 to 25

## Key Interfaces

- Build command: `python -m pipeline.build`
- Dashboard command: `streamlit run dashboard/app.py`
- Test command: `python -m unittest discover -s tests`

## Extension Path

- Add `data/raw/issues/` with additional issue datasets.
- Extend pipeline to aggregate multi-issue time series.
- Add scheduled pipeline execution once local v1 is stable.
