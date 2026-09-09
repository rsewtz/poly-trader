# Current state

Last updated: 2026-09-09. Milestone: NFL historical schedule/result ingestion and
normalization implemented. No predictive model exists.

## Implemented

- Python 3.12+ modular monolith with no runtime dependencies.
- Foundation safeguards: paper-only configuration, offline default status command,
  Prediction contract, research directories, operating manual, and documentation.
- Read-only Polymarket event/market discovery, normalized observations, bounded
  requests/pagination, NFL metadata classification, and market-inspection CLI.
- Trader-intelligence methodology in `TRADER_INTELLIGENCE.md`; research design only.
- NFL schedules/results from one public nflverse CSV release. Source client/parser
  live in `sports/nflverse`; normalized Team/Game/GameResult live in
  `sports/football.py`, shared source lineage in `data/provenance.py`.
- Fixed internal franchise identities with explicit aliases in `sports/teams.py`.
- Versioned local raw CSV captures and manifests under ignored `data/nfl/`, with
  SHA-256 validation and explicit offline replay. No database introduced.
- `poly-trader nfl games --season ... [--week ...] [--team ...]`, with new captures
  by default or strictly offline `--snapshot <capture-directory>`.

## Verification

`make check PYTHON=.venv/bin/python` passed **38 deterministic offline tests** and
syntax compilation on Python 3.12.4. Coverage includes existing discovery/safety
checks plus NFL identity/alias mapping, season and score handling, missing data,
Eastern/UTC and DST handling, provenance, malformed/conflicting CSV, capture
roundtrip/corruption/version checks, offline filtering/replay, and network errors.

A real read-only NFL query on 2026-09-09 retrieved 2,178,206 bytes and validated
7,548 games spanning seasons 1999–2026. It contained 7,276 reported results,
272 future scheduled records, and 259 missing kickoff times. The 2024 season
contained 285 records. These are observed capture counts, not completeness claims.

Example: 2024 Week 1 Baltimore at Kansas City normalized to 20–27 (away/home),
with kickoff `2024-09-06T00:20:00Z`, provider ID `2024_01_BAL_KC`, and internal ID
`nfl:2024:regular:01:nfl-team-003:nfl-team-016`.

Local capture: `data/nfl/20260909T175821603824Z-1190f69ebd29`.
SHA-256: `dca238a4c28e4e79c1f2f95645fa411fe5ecc808440aab6352060d50fd6fb626`.
Explicit offline CLI replay returned the same game and original retrieval time.
Git ignore checks confirmed both CSV and manifest are excluded from version control.
Network access required sandbox approval; `SSL_CERT_FILE=/etc/ssl/cert.pem` used
the system CA bundle with TLS verification enabled. No credentials or order APIs.

## Limitations

NFL source availability, source observation time, and result completion time are
unknown. Current historical scores are result labels, not automatically valid
as-of features. Schedule timestamps reflect the current source revision. A score
pair is `result_reported`, not independent confirmation of a final whistle.
Missing scores remain None; past games with no scores have unknown status.

Franchise IDs survive known alias/relocation changes; week/round/participant
corrections can change the composite game ID and require future reconciliation.
The source may revise/omit records; no automatic revision merging, completeness
certification, preseason coverage, or pre-1999 franchise history is supported.
Cache replay requires compatible normalization versions and environment. See
`DATA_SOURCES.md` for the full source, attribution, and temporal policy.

Polymarket prices remain current reference probabilities; discovery is bounded and
NFL tags include non-game topics. Market-to-game mapping is not implemented.
No predictive model, advanced statistics, trader scoring, feature pipeline,
strategy, backtester, paper execution, or live execution was added.

## Next three tasks (not started)

1. Explicitly map eligible Polymarket markets/outcomes to NFL game identities,
   rejecting ambiguous/non-game matches and accounting for reschedules.
2. Define a frozen training dataset and temporal policy, with evidenced or declared
   conservative result-availability assumptions, chronological splits, and tests.
3. Build a simple baseline probability model and evaluate held-out predictions.

The roadmap records these dependencies. NFL ingestion changes are uncommitted;
prior foundation, trader-intelligence design, and market-discovery commits remain.
