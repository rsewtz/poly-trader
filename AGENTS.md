# Repository operating manual

## Read first

Poly-Trader is a modular Python research and trading platform, initially focused
on Polymarket NFL markets. Read `docs/CURRENT_STATE.md` and `docs/ARCHITECTURE.md`
before significant implementation, then the relevant domain document and
`docs/ROADMAP.md`. Inspect Git status and actual code; plans are not implemented
capabilities. Long-term scope lives in `docs/MASTER_PLAN.md`.

## Rules

- Live trading is off by default and currently unsupported. Never add order
  submission to imports, development commands, notebooks, or ordinary tests.
- Paper trading must precede live trading. Future live adapters need explicit
  configuration, separate credentials, and risk approval; see `docs/RISK.md`.
- Never commit secrets, `.env`, large datasets, or generated model artifacts.
- Preserve event time, availability time, and ingestion time. Features must use
  only information available at prediction time; never substitute current data
  for historical data. See `docs/DATA_SOURCES.md` and `docs/MODELING.md`.
- Models predict; signals inform; strategies propose; risk approves/sizes;
  execution executes approved instructions. Keep these responsibilities separate.
- Trader behavior is uncertain evidence, never automatic ground truth.
- Put reusable logic in `src/poly_trader`, not notebooks. Keep dependencies small
  and justified. Use type hints, explicit inputs, and timezone-aware timestamps.
- Add tests for meaningful behavior, especially temporal and execution boundaries.
  Default tests must be deterministic, offline, and credential-free.
- Do not silently change unrelated code. Inspect existing work before editing.
- Update current state and relevant docs when behavior changes. Record important
  architectural choices in `docs/DECISIONS.md`, including tradeoffs.

## Map and checks

`src/poly_trader` contains domain packages. `tests` uses standard-library unittest.
`notebooks` is exploratory; `experiments` holds reproducible run definitions.
`data`, `results`, and `artifacts` hold ignored local payloads with tracked guides.
Run `python -m unittest discover -s tests -v` after editable installation, or use
`PYTHONPATH=src python3 -m unittest discover -s tests -v` without installation.
`make check` adds syntax compilation. No lint/type-check tools are configured yet.
Do not implement roadmap items without task scope authorizing them.
