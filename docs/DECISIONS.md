# Architectural decision log

Record new decisions with date, status, context, choice, and tradeoffs. Supersede
entries explicitly rather than rewriting the history of an important choice.

## ADR-001 — Python modular monolith

Date: 2026-09-09. Status: accepted.
Python 3.12+, a `src` layout, setuptools packaging, and concept-owned packages fit
research iteration without distributed-system overhead. Separate data, features,
models, signals, strategies, backtesting, risk, execution, and evaluation.
Tradeoff: boundaries are enforced by design/review initially, not process isolation.

## ADR-002 — Minimal foundation dependencies

Date: 2026-09-09. Status: accepted.
Use standard-library runtime code and unittest. Defer HTTP, dataframe, ML,
database, and lint/type-check dependencies until a concrete task justifies them.
Setuptools is a build dependency only. Tradeoff: no automatic lint/type enforcement
or reproducible dependency lock yet; lock research environments when introduced.

## ADR-003 — Paper-only configuration, no executor yet

Date: 2026-09-09. Status: accepted.
Reject all execution modes other than paper. Provide an offline CLI but no order
adapter. Design paper and live around approved instructions later. Tradeoff: paper
trading itself remains work to implement; safety takes precedence over a fake demo.

## ADR-004 — Explicit temporal provenance and research artifacts

Date: 2026-09-09. Status: accepted.
Separate event, availability, and ingestion times; append revisions and use as-of
features. Track experiment definitions and manifests, ignore local payloads.
Tradeoff: these are documented contracts until ingestion/features enforce them.

## ADR-005 — Contracts evolve with use cases

Date: 2026-09-09. Status: accepted.
Implement only the small Prediction record now. Document homes for other domain
objects and add protocols alongside real consumers/adapters. Tradeoff: the initial
packages are intentionally sparse; documentation must accurately distinguish plans
from runnable behavior.

## ADR-006 — Public Gamma discovery and immutable in-memory snapshots

Date: 2026-09-09. Status: accepted.
Use standard-library HTTPS GETs to Gamma events plus dynamic NFL tag lookup.
Normalize provider JSON into data-owned immutable records with Decimal prices and
aware timestamps. Separate NFL heuristics from provider parsing; retain observation
and source-update times independently. Reject ambiguous arrays/invalid values with
record-level warnings. Keep requests bounded and report scan limits.
Tradeoffs: offset pagination is not an atomic census; tag/text heuristics are
incomplete; strict validation can exclude usable portions of malformed records.
No database, SDK, authentication, or trading capability is needed. Add persistence
and stronger capture guarantees only with a concrete historical research workflow.
ADR-005's original Prediction-only scope is expanded by these now-justified records.

## ADR-007 — One NFL schedule provider with explicit franchise identities

Date: 2026-09-09. Status: accepted.
Use the nflverse schedules CSV release for the initial 1999+ schedule/result layer.
It is small, code-accessible, documented, and published in a CC BY 4.0 repository.
Use standard-library CSV/HTTPS/zoneinfo and no dataframe dependency. Separate raw
parsing from Game/Team/GameResult and generic DataProvenance records. Fixed internal
franchise IDs and an explicit alias registry cover relocations without fuzzy matches.
Tradeoffs: source corrections can change week-based game identity; older franchise
history and other providers need deliberate mapping extensions. Results have no
verified completion/publication timestamps, so historical availability stays unknown.

## ADR-008 — Versioned local NFL captures before modeling

Date: 2026-09-09. Status: accepted.
Persist exact raw CSV plus source/checksum/version/receipt/coverage manifests in new
ignored capture directories. Require explicit snapshot selection for offline replay;
never silently refresh a missing cache or overwrite a capture. Reject malformed or
conflicting source records as a whole dataset. Source and normalized schema versions
must accompany later experiments; no database or automatic revision merging yet.
Tradeoffs: full small-file downloads, duplicated raw captures, stricter ingestion
failures, and dependence on matching code/timezone environments. Raw capture/replay
supports reproducibility, not historical availability or guaranteed source accuracy.
