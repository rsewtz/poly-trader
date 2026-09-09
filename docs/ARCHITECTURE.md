# Architecture

## Shape

One installable Python modular monolith (`src/poly_trader`). No services,
message bus, database, ML framework, or dependency-injection framework is needed
for the foundation. Packages establish ownership, not completed capabilities.
The only domain object implemented today is `models.prediction.Prediction`.

## Boundaries and flow

```text
polymarket / sports / traders source adapters
                    |
                    v
            data + provenance
              |           |
              v           v
           features     signals (including trader research)
              |           |
              v           |
            models        |
              |           |
              +-----+-----+  market observations
                    v              |
                 strategies <------+
                    | TradeProposal
                    v
                   risk
                    | approved, sized instruction
                    v
                execution (paper first)
                    | fills / positions / accounting
                    v
                evaluation
```

Models consume features and produce probabilities; they do not select trades.
Signals are evidence with source, availability, and uncertainty. Strategies use
predictions, signals, and available prices to propose trades. Risk can reject or
reduce proposals. Execution accepts only approved instructions and reports actual
or simulated fills. A proposal is never a fill.

Backtesting will orchestrate the same feature/model/strategy/risk components with
an explicit historical clock and simulated execution. Evaluation consumes
predictions, realized labels, and trading ledgers independently. CLI/application
orchestration wires components; domain code must not import the CLI or construct
network clients on import. Research code uses source modules.

## Ownership of future contracts

| Home | Likely concepts / responsibility |
| --- | --- |
| `data` | Market, Event, Outcome, PriceSnapshot, OrderBookSnapshot; provenance and storage contracts |
| `polymarket` | Read-only provider clients and normalization into `data` records |
| `sports` | Game, Team, Player; sport-specific source mapping |
| `traders` | Wallet, historical public Trade, TraderScore and research methods |
| `features` | As-of feature construction and feature lineage |
| `models` | Prediction (implemented), ModelMetadata and model interfaces |
| `signals` | Signal, including model-independent evidence |
| `strategies` | TradeProposal and opportunity-selection interfaces |
| `risk` | Limits, exposure checks and approved order instructions |
| `execution` | Execution/fill, Position, paper and later isolated live adapters |
| `backtesting` | Replay clock, historical simulation and StrategyResult |
| `evaluation` | Prediction and trading metric calculations |

A public historical trade and our execution fill have different provenance and
must not be represented ambiguously. Cross-package records live with the owning
concept, not a universal `utils` or `common` dumping ground. Add small typed
protocols when the first implementation/use case needs them; avoid inventing a
large inheritance hierarchy. Future paper/live adapters should implement the same
approved-instruction/fill contract while retaining separate configuration and
construction paths. Models should eventually expose a typed prediction interface
consuming an explicit as-of feature batch, with fitting kept separate from inference.

## Time and reproducibility

Use aware timestamps and normalize persisted times to UTC. Distinguish event
time, first source availability, and local ingestion time. The usable timestamp
must respect the scenario: public availability for historical research, and actual
receipt time for a simulation of our operational system. Revisions append versions;
never overwrite history silently. Join features by availability at the prediction
cutoff, not merely by game date. Details: `DATA_SOURCES.md` and `MODELING.md`.

Research outputs must link dataset versions, code revision (including dirty state),
configuration, environment, model version, and seed. No persistence backend has
been selected. Prefer a simple local backend once actual query patterns are known.
