# Data sources and temporal policy

## Candidate sources (not integrations)

| Source category | Intended use | Validation before implementation |
| --- | --- | --- |
| Polymarket public market metadata | Discovery, outcomes, resolution rules | Official API contract, pagination, NFL classification, terms |
| Polymarket prices/order books | Probability comparison and fill research | Historical coverage, quote timestamps, spread/depth, rate limits |
| Public wallet/trade history | Trader-quality research | Coverage, identity ambiguity, cash flows, missing history |
| Historical NFL schedules/results | Game identity and labels | Source license, revisions, reschedules, neutral venues |
| Future injury/weather/stats/sportsbooks | Additional features | Publication timestamps, historical revisions, redistribution rights |

No endpoint, vendor, license, or coverage claim has been verified in this setup.
Consult current official documentation before selecting clients. Keep credentials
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
No storage engine or data provider is chosen yet.
