# Risk and execution safety

## Current safeguards

The only supported execution configuration is `paper`, including the default.
Any other value fails configuration validation. There is no order client, paper
fill implementation, live adapter, credential loading, or network activity in the
offline status command. Explicit market-discovery commands perform only public
Gamma GETs. A paper-mode status message is not evidence that paper trading is implemented.

## Planned boundary

Strategies produce proposals. Risk independently checks identity, quote freshness,
price bounds, available cash, per-market/event limits, correlated exposures, and
portfolio limits before producing an approved, sized instruction. Execution must
not accept a raw proposal. Approval should carry timestamp/expiry and be checked
again when executing; a typed object alone cannot secure a live trading system.

Paper execution comes first, with explicit fees, spread, liquidity, slippage,
partial/rejected fill rules, and a ledger supporting reconciliation. Backtests must
use historical quotes and disclose fill assumptions; a midprice is not a guaranteed
fill. Report ROI alongside drawdown, trade count, exposure, and closing-line value.
Account for settlements, cancellations, and ambiguous market/game mappings.

A future live adapter must be constructed separately behind explicit opt-in
configuration and separate credentials, with account/environment checks, kill
switches, bounded orders, idempotency, stale-data rejection, reconciliation, and
monitoring. Live mode must never be reachable through an ordinary development or
test command. This is a future design gate, not a claim of implemented controls.
