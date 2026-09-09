# Data sources and temporal policy

## Source scope

| Source category | Intended use | Validation before implementation |
| --- | --- | --- |
| Polymarket public market metadata | Discovery, outcomes, resolution rules | Official API contract, pagination, NFL classification, terms |
| Polymarket prices/order books | Probability comparison and fill research | Historical coverage, quote timestamps, spread/depth, rate limits |
| Public wallet/trade history | Trader-quality research | Coverage, identity ambiguity, cash flows, missing history |
| Historical NFL schedules/results | Game identity and labels | Source license, revisions, reschedules, neutral venues |
| Future injury/weather/stats/sportsbooks | Additional features | Publication timestamps, historical revisions, redistribution rights |

Gamma public discovery endpoints were checked against official documentation for
Phase 1. NFL schedules now use the nflverse release documented below. Other
providers and their historical coverage/usage terms remain unverified. Consult current official documentation before expanding usage. Keep credentials
out of fixtures, logs, notebooks, and committed configuration.

## Required data semantics

Preserve source identifier, stable entity IDs, event time, availability time,
ingestion time, schema version, and source/version references. A historical game
result is a label available after the result became public, not a pregame feature.
Ingestion time today does not establish when information was public historically.
When availability cannot be established, exclude the field from historical
features or record and justify a conservative lag assumption.

Store revisions as new observations, retaining original values. Do not use final
rosters, revised injury status, end-of-season statistics, or current wallet ranks
as if known earlier. Do not use a current price endpoint to fill historical gaps.
Distinguish tradable quotes from last-trade/midpoint/reference probabilities.

Versioned dataset manifests should include source, retrieval time, coverage,
schema version, checksum, transformation/code version, local/remote location,
license/usage notes, and known missingness. Large payloads live in ignored `data/`;
reviewed small synthetic fixtures belong in `tests/fixtures/` when needed.
Gamma discovery remains in memory. NFL schedule captures now use local CSV files
and manifests, without a database.

## Implemented Gamma integration (2026-09-09)

Official references reviewed:

- [Market-data overview](https://docs.polymarket.com/market-data/overview)
- [List events and nested markets](https://docs.polymarket.com/api-reference/events/list-events)
- [Get tag by slug](https://docs.polymarket.com/api-reference/tags/get-tag-by-slug)
- [Market discovery guide](https://docs.polymarket.com/market-data/discover-markets)

The client performs public GETs against `https://gamma-api.polymarket.com/events`
and, for NFL mode, `/tags/slug/nfl`. Events requests use `active=true`,
`closed=false`, `order=id`, `ascending=true`, bounded `limit`/`offset`, and optional
`tag_id`. No CLOB, wallet, authenticated, or order endpoints are called.
Timeout is 15 seconds per request, at most three attempts with short exponential
backoff for network errors and HTTP 429/500/502/503/504. Certificate errors fail
immediately with CA configuration guidance. Other HTTP/schema errors are not retried.

### Normalization and temporal meaning

- Required event ID/title and market ID/question/outcomes must be valid. Optional
  metadata is None when absent. Malformed supplied values skip the record with a
  warning, including naive/date-only timestamps; no timezone is guessed.
- `outcomes`, `outcomePrices`, and `clobTokenIds` can be JSON-encoded strings or
  arrays. Supplied arrays must have equal lengths. Missing prices/tokens remain
  None. Prices are finite Decimal values in [0, 1]; their sum is not forced to one.
- Preserve market/event IDs, condition ID, question ID, and per-outcome token ID.
  Tokens are references for future order-book reads, not execution instructions.
- `observed_at` is our UTC receipt/parse timestamp per successful event page;
  `source_updated_at` maps market `updatedAt`. Neither establishes when a quote
  first became public, and `updatedAt` is not guaranteed to be a price timestamp.
- `startDate`/`endDate` retain provider schedule semantics. `gameStartTime` is kept
  separately. `closedTime` means closure, not verified resolution; no resolved-at
  timestamp is inferred from an end date or a closed flag.

### Coverage and price limitations

Gamma `outcomePrices` are reference implied probabilities; this integration does
not obtain executable bid/ask prices, depth, slippage, or independent quote times.
Active/open flags do not establish order acceptance, freshness, or tradability.
The API can have absent metadata, stale dates, changing taxonomy, and empty results.
NFL tag filtering misses untagged events; text classification can miss team-only
markets and include related non-game topics such as retirements or halftime shows.
Generic "football" alone is deliberately insufficient to label an event NFL.

A short page ends the scan. A full final page reports that more events may exist.
Offset pagination can miss records when the catalog changes during requests;
repeated (event, market) pairs are deduplicated, but completeness is not guaranteed.
All observations are current/in-memory and must not be substituted for historical
as-of data in later backtests.

### Actual read-only checks

On 2026-09-09 the NFL query (two events, one page) returned two active/open markets,
including rule-change and player-retirement topics. The general query with the same
scan bounds returned five markets. Both reported the scan limit; neither was a full
catalog scan. Local Python required `SSL_CERT_FILE=/etc/ssl/cert.pem` to use the
system trust bundle; TLS verification remained enabled. No payloads were persisted.

## Implemented NFL schedules/results (2026-09-09)

Source: [nflverse schedules release](https://github.com/nflverse/nflverse-data/releases/tag/schedules),
asset `games.csv`, at
`https://github.com/nflverse/nflverse-data/releases/download/schedules/games.csv`.
This is one provider, not a multi-source reconciliation system. The
[nflreadr schedule documentation](https://nflreadr.nflverse.com/reference/load_schedules.html)
credits Lee Sharpe as schedule maintainer. The release repository publishes
[CC BY 4.0](https://github.com/nflverse/nflverse-data/blob/main/LICENSE.md).
Retain nflverse/Lee Sharpe attribution, the license link, and a description of
normalization when sharing derived data; the capture manifest includes attribution.
This license statement applies to the selected release repository, not every NFL
provider or third-party asset. No team logos or other media are downloaded.

Field semantics were checked against the current
[schedule dictionary CSV](https://raw.githubusercontent.com/nflverse/nflreadr/main/data-raw/dictionary_schedules.csv).
The older nfldata DATASETS.md has outdated identifiers/week conventions; the
adapter uses the current human-readable `game_id`, not the old numeric ID.

### Coverage and mapping

The verified capture contains 7,548 records spanning seasons 1999–2026, including
regular-season and postseason games; no preseason integration is provided. There
were 7,276 reported results, 272 future scheduled records, and 259 missing kickoff
times. The 2024 season contains 285 records. Counts describe this capture, not a
promise of future completeness. The asset is updated in place and can revise or
omit games. An absent game cannot be inferred to be a bye, cancellation, or loss.

Normalize season as the football season, not kickoff's calendar year; January and
February games can belong to the preceding season. Map `REG/WC/DIV/CON/SB` to
`regular/wild_card/divisional/conference/super_bowl`. Retain source week; the regular
season expanded in 2021, so week alone does not identify playoff rounds.
Home/away are designated sides; `location=Neutral` retains neutral-site context.

Fixed internal IDs in `sports/teams.py` identify franchises. Explicit source aliases
cover relocations (`OAK/LV`, `SD/LAC`, `STL/LA/LAR`) and spelling variants (`JAC/JAX`,
`WAS/WSH`). No fuzzy team matching is performed. Unknown aliases fail ingestion.
Franchise labels are not historical city labels; exact provider codes remain in
the raw capture and provider game ID. The registry covers the selected 1999+ scope,
not all historical NFL franchise lineage.

Internal game IDs combine season, normalized game type, source week, and stable
away/home team IDs. Kickoff changes do not alter identity. A provider correction to
week, round, or participants can change the ID and needs explicit future identity
reconciliation; do not silently merge those revisions. Provider IDs are retained
and checked against row season/week/participants.

### Time, scores, and status

`gameday` plus `gametime` uses the documented `America/New_York` timezone, even for
international games; convert to UTC with DST rules. Reject ambiguous/nonexistent
local times rather than guessing. If time is missing, preserve the date with
`scheduled_start=None`; do not invent a midnight kickoff. These are the provider's
current schedule values, not the original pregame schedule or a verified actual
kickoff history.

Both scores present creates a `GameResult` and status `result_reported`; zeros and
ties are preserved. This reflects the provider's score report, not an independently
verified final whistle. One missing score, a negative/fractional score, or reported
scores for a future scheduled date/time rejects the dataset. Both scores missing
remains `result=None`: a known future kickoff is `scheduled`, otherwise `unknown`.
Do not infer postponement/cancellation, zero scores, or a final result from elapsed
time alone. `GameResult.completed_at` remains None.

`DataProvenance.retrieved_at` is our aware UTC receipt time; `source_observed_at`
and `available_at` remain None because this source does not provide row-level
observation/publication timestamps. Event time is represented separately by the
game's schedule fields and unknown result-completion time. Neither kickoff, file
HTTP metadata, nor retrieval time is proof that a result/revision was available
at a past model cutoff. Cached replay preserves original retrieval time and rejects
manifests asserting unsupported historical availability.

Current final scores can be research labels. Using earlier games' scores as features
still requires an explicit availability/lag policy or better historical evidence;
no as-of feature API or automatic historical availability claim is implemented.
Raw CSV includes additional fields such as odds/weather; they are retained only as
source bytes, never normalized or made available as modeling features in this phase.

### Captures, reproducibility, and failures

Each online query downloads the full small CSV once (20-second timeout, at most
three attempts, 10 MiB cap), validates it, then writes a new ignored
`data/nfl/<receipt-time>-<unique-id>/` directory containing `games.csv` and
`manifest.json`. No existing capture is overwritten. The manifest records source
URL, SHA-256, retrieval time, license/attribution, schema/normalizer/team-map versions,
Python version, source timezone, and observed season/record coverage.

`--snapshot <directory>` performs checksum-verified offline replay with no network
fallback and no timestamp refresh. Use the exact capture/checksum and code revision
in experiment manifests. Re-normalization requires matching recorded normalizer and
team-map versions; bump those versions when semantics change. Keep the matching
Python/timezone environment for exact replay; system timezone data is not pinned
by this foundation. A checksum identifies content, not source authenticity or
historical availability. Local manifests are provenance records, not signed proofs.

Malformed CSV, missing required columns, inconsistent IDs, unknown teams, and
conflicting duplicates fail the full capture rather than return partial research
data. Identical normalized duplicate rows are deduplicated. Empty filtered results
are valid and report captured seasons; an empty source file fails validation.
Disk/cache/network errors surface as CLI errors. No database or latest-cache pointer
exists; every refresh is explicit, and interrupted captures lacking a valid manifest
are unusable. Local payloads/manifests are ignored by Git; share small reviewed
experiment references deliberately.
