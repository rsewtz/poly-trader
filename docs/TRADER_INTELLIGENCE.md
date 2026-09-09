# Trader intelligence

Goal: measure repeatable, relevant trading skill rather than rank raw total P&L.
No wallet ingestion, score, or ranking is implemented yet.

Research candidate dimensions independently before combining them: returns and
cash flows, risk-adjusted returns, consistency, sample size, closing-line value,
entry timing, subsequent price movement, NFL specialization, drawdown,
concentration, and dependence on one-off jackpots. Document units, observation
windows, uncertainty, and data completeness for each measure.

Public wallets are not necessarily distinct people; transfers, multiple wallets,
hedges elsewhere, unrealized inventory, and missing history can distort returns.
Control for survivorship and selection bias. Compare specialists within relevant
market types and liquidity regimes. Small samples need uncertainty estimates or
shrinkage, not confident ranks.

Historical scores must use only trades and outcomes known by their scoring cutoff.
Closing prices and post-trade movement become available later: useful evaluation
labels, but unavailable contemporaneous inputs. Validate incremental predictive
value on later held-out periods before introducing a trader signal to strategies
or models. Copying a successful wallet is not assumed to be profitable or feasible.
