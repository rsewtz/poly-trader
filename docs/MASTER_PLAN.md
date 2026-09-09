# Master plan

## Mission

Build a reproducible quantitative prediction-market research and trading platform.
Start with NFL Polymarket markets, measure predictive quality and realistic trading
outcomes, and expand only after evidence supports the additional complexity.

## Phases and gates

0. **Foundation (this setup):** modular Python package, operating rules,
   reproducibility conventions, safe configuration, documentation, offline tests.
1. **Version 0 research:** read-only NFL market discovery and normalization;
   historical NFL ingestion; a simple probability baseline; probability/price
   comparison; initial trader-quality research; paper proposals; basic historical
   evaluation. Deliver these incrementally, not as one large integration.
2. **Repeatable experiments and paper execution:** chronological replay,
   explicit costs and fill assumptions, risk sizing, persistent paper accounting,
   versioned datasets/models/configuration, and held-out evaluation.
3. **Richer NFL research:** score distributions, player props, advanced statistics,
   injury/weather/sportsbook data, multiple models and ensembles, multiple
   strategies, and trader signals. Each addition must show incremental value.
4. **Controlled live operations:** only after paper validation, risk limits,
   reconciliation, monitoring, explicit credentials/configuration, and a separately
   reviewed live design. No profitability or operational safety is assumed.
5. **Broader platform:** additional sports, portfolio controls, automated
   experiments, continuous evaluation, and governed retraining/deployment.

Success includes calibration, honest out-of-sample results, reproducible runs,
and reliable operations; raw P&L alone is insufficient. Architecture remains a
modular monolith until concrete deployment requirements justify separation.
