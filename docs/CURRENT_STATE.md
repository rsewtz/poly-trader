# Current state

Last updated: 2026-09-09. Milestone: Version 0 Phase 1 complete — read-only
Polymarket event/market discovery and normalization.

## Implemented

- Python 3.12+ modular package; no runtime dependencies added.
- `polymarket/client.py`: allowlisted public Gamma GET requests, verified TLS,
  request timeout, bounded transient retries, understandable failures.
- `polymarket/normalize.py`: JSON mapping and validation into immutable
  `data/markets.py` Event, Market, Outcome, and MarketSnapshot records.
- Provider discovery with bounded event pagination, dynamic NFL tag lookup,
  active/open nested-market filtering, deduplication, and explicit warnings/limits.
- `sports/nfl.py`: independent metadata classification with inspectable evidence.
- `poly-trader markets list` and `poly-trader markets nfl`: human-readable current
  observations, event relationships, prices, condition IDs, and outcome token IDs.
- Existing Prediction contract, paper-only configuration, offline default status,
  foundation documentation, and ignored local research directories retained.

## Verification

`make check PYTHON=.venv/bin/python` passed all **21 deterministic offline tests**
and syntax compilation on Python 3.12.4. Tests cover string/native arrays, Decimal
prices, absent/invalid fields, aware timestamps, NFL ambiguity, pagination and
limits, malformed records, nested market status, HTTP retries/errors, TLS failure,
CLI output, and the original foundation safeguards.

Actual public queries succeeded on 2026-09-09:

- NFL: `--page-size 2 --max-pages 1 --limit 2` returned two active/open markets,
  including market 696293 (NFL rule change) and 904739 (player retirement).
- General list: `--page-size 2 --max-pages 1 --limit 1` found five active/open
  markets across two events and displayed one.

Both scans reported their page limit. Python's default CA configuration initially
failed certificate verification; `SSL_CERT_FILE=/etc/ssl/cert.pem` enabled the
system CA bundle, preserving verification. Requests required sandbox network
approval. No order endpoints, wallets, credentials, or persistent payloads were used.

## Limits and not implemented

Prices are Gamma references, not executable quotes or verified historical prices.
Observed time is local receipt/parse time; source `updatedAt` does not establish
first availability. Missing metadata remains None; invalid records produce warnings.
NFL discovery depends on tags and conservative text evidence, includes non-game
NFL topics, and is incomplete. Bounded offset scans are not an atomic/full census.
See `DATA_SOURCES.md` for the detailed field and coverage policy.

No historical NFL ingestion, model implementation/training, trader scoring,
strategy, backtester, paper executor, or live executor exists. No database was added.
Records remain in memory; future persistence belongs after normalization with
versioned provenance. No dependency lockfile exists because research dependencies
have not yet been selected.

## Next three recommended tasks (not started)

1. Select and implement historical NFL schedule/result ingestion with source
   provenance, revisions, and versioned local dataset manifests.
2. Add stable NFL game/team identity mapping to discovered markets, with explicit
   handling for reschedules, non-game markets, and ambiguous resolution rules.
3. Build a reproducible baseline probability pipeline with point-in-time features,
   chronological splits, and Brier/log-loss evaluation.

The longer-term sequence remains in `ROADMAP.md`. Git contains the initial
foundation commit; Phase 1 changes are currently uncommitted for review.
