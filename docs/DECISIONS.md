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
