# AGENTS

## Project Intent

This repository is a Data Engineering and Analytics portfolio project.
The goal is to convert unstructured UK signal intelligence research into reproducible, validated datasets and an interactive Streamlit dashboard.

## Non-Negotiables

- Keep source intelligence docs in the repository root as canonical narrative context.
- Keep pipeline inputs in `data/raw` and generated outputs in `data/processed`.
- Never hand-edit files in `data/processed`; rebuild using `python -m pipeline.build`.
- Preserve column names in schema tables unless migration notes are added to `docs/ARCHITECTURE.md`.

## Development Rules

- Run `python -m pipeline.build` after any change to raw data or pipeline logic.
- Run `python -m unittest discover -s tests` before shipping.
- Keep dashboard views decision-focused and source-attributed.
- Prefer ASCII text.

## Portfolio Framing

This project should demonstrate:

1. schema design for semi-structured intelligence
2. data validation and quality gates
3. reproducible transformation workflow
4. analytics dashboard design for decision support
