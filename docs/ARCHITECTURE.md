# Architecture

## Shape

One installable Python modular monolith (`src/poly_trader`). No services,
message bus, database, ML framework, or dependency-injection framework is needed
for the foundation. Packages establish ownership, not completed capabilities.
Implemented domain records include `models.prediction.Prediction` and the
read-only market observation contracts in `data/markets.py`, football records in
`sports/football.py`, and `data/provenance.py`.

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
configuration, environment, model version, and seed. NFL ingestion uses versioned
local CSV captures with manifests; no database has been selected.

## Phase 1: implemented read-only discovery

```text
Gamma GET /tags/slug/nfl (NFL mode only) + GET /events
  -> polymarket.client.GammaClient (TLS, timeout, bounded retries)
  -> polymarket.normalize (provider JSON validation/mapping)
  -> data.markets Event / Market / Outcome / MarketSnapshot
  -> polymarket.provider.PolymarketProvider.discover
  -> sports.nfl.nfl_reasons + CLI display
```

The client exposes only two allowlisted public GET paths. Raw JSON is confined to
`polymarket`; application consumers receive a `DiscoveryResult` containing immutable
snapshots, warnings, page count, and a scan-limit indicator. A network/top-level
schema error fails the call; invalid individual events/markets are skipped with
context. Event-level filters are followed by explicit nested-market active/open
checks. Missing state is excluded with a warning. Missing optional fields remain
None; invalid supplied fields reject that record instead of silently repairing it.

`Event` retains parent metadata. `Market.event_id` refers to it; `Outcome.index`
preserves the provider's outcome/token ordering. Snapshot prices align by index,
use Decimal, and are neither complemented nor renormalized. A market may appear
under multiple events: deduplication is by (event ID, market ID), preserving each
relationship while avoiding repeated-page duplicates. This is not portfolio data.

NFL filtering resolves a tag ID dynamically, then checks metadata for NFL,
National Football League, or Super Bowl evidence. Classification is independently
usable on any normalized snapshot. No team-name or matchup-specific rules exist.

Polymarket discovery remains in memory. A future persistence adapter should accept normalized
observations plus versioned source/provenance records at this boundary, rather than
put database code into the HTTP client. No raw snapshots are saved automatically.
Offset scans of a changing catalog are not atomic historical datasets; a future
capture workflow will need durable provenance and stronger pagination guarantees.

## NFL historical ingestion: implemented

```text
nflverse public schedule CSV release
  -> sports.nflverse.client (GET-only, timeout/retries/size limit)
  -> sports.nflverse.normalize + sports.teams registry
  -> sports.football Game / Team / GameResult + data.DataProvenance
  -> sports.nflverse.provider.GameDataset (season/week/team filtering)
  -> CLI or future research callers
```

`data/provenance.py` owns shared source lineage. Football-specific records and
identity policy live in `sports`; raw column names stay inside `sports/nflverse`.
`sports/nfl.py` still classifies Polymarket metadata; it is not a game identity
resolver, and no market-to-game matching is implemented here. `sports/nfl_cli.py`
handles NFL presentation while the root CLI dispatches commands after safety
configuration validation. Imports and the default status command remain offline.

The provider normalizes and validates the full capture before selecting records.
A bad row fails the dataset rather than silently dropping historical observations.
Fixed franchise IDs avoid making provider abbreviations part of downstream identity.
Results are nested separately from the game schedule, with unavailable completion
and publication times explicit. These records do not offer an as-of feature view.

`sports/nflverse/cache.py` persists source bytes and a versioned manifest only after
successful validation. Separate capture directories preserve successive revisions;
there is no automatic merging or overwrite. `--snapshot` verifies the checksum,
checks normalization versions, and rebuilds the same records without contacting the
provider or changing provenance. It is a small provider-specific capture mechanism,
not a general database framework. A future normalized store can consume `GameDataset`
without parsing CSV or inheriting provider field names.

No predictive model, advanced statistics, strategy, or execution code is part of
this dependency. Temporal semantics and source limitations are detailed in
`DATA_SOURCES.md`; experiments must cite both capture checksum and code version.
