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
Phase 1. Historical coverage, licensing/redistribution terms, and other sources
remain unverified. Consult current official documentation before expanding usage. Keep credentials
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
Gamma is the first provider; no storage engine has been selected.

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
