# Trader intelligence research framework

Research proposal, 2026-09-09. **Not implemented or empirically validated.**
The repository implements read-only market discovery; `traders` and `signals`
remain placeholders. This document authorizes no scoring or execution work.
See [architecture](ARCHITECTURE.md), [temporal policy](DATA_SOURCES.md), and
[modeling](MODELING.md). All numerical defaults below are hypotheses to register,
test, and version, not established statistical constants.

## Research objective

Estimate four different quantities: repeatable trading skill, the domain in which
it occurs, uncertainty in that estimate, and incremental information in a new
trade at the price and time when our system observes it. Total dollar profit is
an accounting diagnostic, not a wallet ranking rule. A profitable market maker,
arbitrageur, or incentive farmer need not forecast outcomes better than consensus.
A skilled directional trader can also submit an uninformative hedge or act after
the useful price movement has occurred.

The unit is an observed public wallet, not a verified person. Use language such
as “evidence of NFL pregame skill,” not “proven sharp.” Scores are evidence for
signals; models predict, strategies propose, risk sizes/approves, and execution
acts only on approved instructions. Nothing here implies automatic copying,
contrarian trading against low scores, or live order submission.

## Population, accounting, and independent observations

Build a market-first cohort from historically observed eligible markets and all
observable participants, including losing, inactive, and subsequently disappeared
wallets. Freeze inclusion rules before observing returns. Do not seed the study
with today's leaderboard or only today's open markets. Record when each wallet
was discoverable, acquisition channel, left/right history boundaries, exclusions,
and capture failures. A bounded sample is a sample, not a census. Report results
conditional on observed coverage; weighting cannot recover an unknown population.

Begin with NFL pregame game-winner markets with verified game/outcome mappings.
Keep spreads, totals, props, futures, in-play trades, and NFL-related non-game
questions separate. Existing NFL tags include topics such as retirement and rule
changes and do not establish game identity. Expand only after coverage audits.

Reconstruct a chronological ledger of buys, sells, inventory, settlement payouts,
fees, transfers, splits, merges, conversions, and rewards. Separate prediction
P&L from rebates/rewards and funding flows. Choose and version FIFO lot accounting;
validate cash and token conservation and reconcile to position observations.
Transfers with unknown basis make affected accounting unavailable, not profitable.
A sale of existing inventory is an exit, not automatically a new bearish forecast.
Buying both complementary tokens can be a hedge, not two independent predictions.
Never assume off-platform hedges, total wealth, intent, or wallet ownership are known.

Use two linked observation types:

- **Decision episode:** a wallet's net inventory increase in one outcome, grouping
  consecutive fills within a fixed five-minute window anchored at its first fill.
  Separate reductions and hedges. Retain fills and price/size details. Eligible
  directional episodes must have interpretable inventory and a pre-entry quote.
- **Event cluster:** all related episodes/markets for one game or underlying
  resolution event. Aggregate episodes equally within each cluster before
  aggregating clusters. A hundred fills in one game count as at most one event.
  Team-season futures and shared news can induce dependence across games; retain
  team, season, week, and news grouping where known for sensitivity analysis.

Report actual dollar P&L alongside standardized outcomes. For a fully accounted
closed event, net P&L is sale/settlement proceeds minus acquired inventory cost
and fees, without double-counting returned collateral. Standardized return is
net P&L divided by peak capital at risk in that event; exclude unknown/zero
capital denominators. This is an event return, **not** whole-wallet ROI. True
wallet time-weighted returns require complete cash flows and marked equity.
Open inventory losses must remain visible in marked P&L and drawdown; closing
winners while retaining losers must not manufacture apparent consistency.

## Metrics and their interpretation

Let `s=+1` for an eligible increase in the canonical YES outcome and `s=-1` for
an increase in the complementary NO outcome. Express prices in canonical YES
probability units; `p_entry=1-p_NO` for a NO purchase only for verified binary
complements. Let `p0` be a fresh pre-entry consensus midpoint, `pc` the specified
closing reference, and `y` the eventual verified payout in YES units.
Report directional price differences in probability points (0.01 = one point).
Multi-outcome contracts need outcome vectors and are outside the initial score.

| Metric | Definition / use | Limitation / availability |
| --- | --- | --- |
| Realized return | Event net P&L / peak capital at risk; robust event mean | Closed episodes alone select winners; require open-inventory diagnostics |
| Risk-adjusted return | Mean standardized event return / downside RMS, `sqrt(mean(min(r,0)^2))`, with a training-fitted floor | Non-annualized Sortino-like statistic, not IID Sharpe; unreliable with few losses |
| CLV / average edge captured | Event mean of `s*(pc-p_entry)` minus per-share trading fees | Benchmark edge proxy, not true expected profit; only available after close reference |
| Post-entry movement | `s*(p(t+h)-p0)` at fixed 5m, 1h, 24h horizons; V0 uses 1h | Future label; own impact, news, stale quotes and spread bounce can mimic skill |
| Consensus-relative outcome edge | `s*(y-p0)`, event-averaged | Tests direction against entry consensus; distinct from realized exit P&L |
| Consistency | Fraction of active months with positive mean consensus-relative outcome edge | Require at least five mature event clusters per month; sparse months unavailable |
| Stability | Recent vs earlier edge, rolling intervals, rank persistence | Drift and overlapping windows; no claims from one season |
| Drawdown | Maximum decline in fixed-unit marked research equity divided by fixed starting capital | Requires fresh marks, flows and open losses; not actual personal wealth |
| Concentration | Event exposure HHI, maximum event share, top-profit-event share | Domain specialization is not itself concentration risk |
| Activity | Episodes/event, active months, last observed trade, median holding time | Frequency alone earns no score points; inactivity lowers freshness |
| Calibration | Brier/log loss and reliability of an explicit inferred probability model, if validated | A purchase price is not the trader's subjective probability |

CLV for pregame NFL uses the latest valid quote at or before five minutes before
actual kickoff, with maximum age 60 seconds. It must precede play; no quote after
kickoff may fill a gap. Exclude entries after that benchmark from this stratum.
Store both scheduled-time information available then and actual start provenance;
use the latter only once known. Post-movement horizons that cross kickoff are
missing for this pregame stratum. Evaluate in-play separately with game-state
and feed latency controls; do not use a final 0/1 resolution price as CLV.

External sportsbook consensus can be a secondary benchmark only with archived
quotes, vig removal, identical outcome/rules, and publication times. Polymarket
consensus may be biased and partially affected by the wallet itself. Compare
movement from pre-entry midpoint as above and, separately, from the first fresh
post-fill midpoint to isolate immediate impact. Reject stale/untradeable quotes;
last trade, midpoint and executable bid/ask are different observations.

A trader's entry implies a choice under constraints, not a numerical forecast.
Do not calculate “trader calibration” by pretending entries are stated beliefs.
V1 can evaluate a training-fitted mapping from signal to probabilities against
consensus using Brier/log loss; label that **signal calibration**.

## Strict historical validity

Every raw record, derived metric, score, and taxonomy/linkage revision retains
`event_time`, `source_available_at` (nullable with evidence), `ingested_at`, version,
and lineage. Timestamps are aware UTC. A metric's availability is the maximum
availability of all its dependencies, including fees, settlement and benchmarks.

At prediction cutoff `t`, use only dependencies with usable time **strictly less
than t**. Operational replay uses receipt time (and any later known availability);
public-information research uses evidenced public availability plus a declared
observation lag. Backfills without historical availability cannot establish an
operational backtest. Unknown availability is excluded from primary historical
features; conservative lag scenarios are sensitivity analyses, clearly labeled.
No current API aggregate or revised metadata can be backdated from trade time.

Example: a Monday entry has Friday CLV and Sunday settlement. Tuesday's score
can include its known inventory but neither CLV nor outcome edge. Saturday can
include CLV if received by then. Settlement enters only after its verified result
became available. Pending labels are missing, never zero or assumed losses.

Use an immutable score snapshot from before the new trade's observation time.
Exclude that current underlying event from the wallet's skill evidence to avoid
circularity from earlier moves in the same game. Closing references and eventual
price moves evaluate this trade later; they cannot justify it contemporaneously.
As-of enforcement covers cohort membership, domain labels, wallet clusters,
normalizers, priors, thresholds, and trained weights, not just raw fills.
Append corrections and recompute later versions without overwriting old snapshots.

## Provisional V0 Trader Quality Score

### Window and normalization

Score each domain/market-type stratum separately over the trailing 730 days,
with event weights `a_g=2^(-age_days/180)`. Age is measured from the event's first
eligible decision, using only metric labels already available. Also report 90-day,
365-day and lifetime diagnostics without selecting the best window after the fact.

For each component calculate its wallet statistic using event-cluster weighting.
Winsorize event returns at training-cohort 1st/99th percentiles; retain uncapped
P&L and tail-loss reports. Other outlier handling must be versioned. In a prior
training period, fit component median `m_k` and scale
`b_k=max(1.4826*MAD_k, epsilon_k)`. Set and record a positive scale floor in that
component's units before validation; if scale/cohort is not estimable, mark the
component unavailable. Normalize `z_k=clip((x_k-m_k)/b_k,-3,3)/3`.
All components below are oriented so larger is better. Never fit normalization
on the evaluation period or today's surviving wallets. Use stratum-specific
cohorts; where sparse, widen to the domain's market type and flag the change,
not an unrelated sport. If no adequate reference exists, abstain.

| Component | Weight | Wallet statistic |
| --- | ---: | --- |
| C: CLV | 0.25 | Recency-weighted event mean net CLV |
| E: outcome edge | 0.25 | Recency-weighted event mean `s*(y-p0)` |
| R: realized return | 0.15 | Recency-weighted winsorized standardized event return |
| A: downside-adjusted return | 0.10 | Return mean / floored downside RMS |
| M: later movement | 0.10 | Recency-weighted event mean 1h directional midpoint movement |
| K: consistency | 0.10 | Positive eligible months / eligible months |
| D: drawdown control | 0.05 | Negative maximum drawdown of marked fixed-unit research equity |

For D, use one unit of maximum capital at risk per game allocated across its
eligible positions, a fixed 100-unit starting equity, and record every mark and
funding assumption. It is a research portfolio diagnostic; absent reliable marks,
D is missing. Do not infer D from a realized-only curve.

CLV and outcome edge receive half the weight because the target is predictive
information beyond consensus. Returns retain economic relevance. Risk and
consistency restrain lucky/fragile records. Correlation among these components
means this is not seven independent pieces of evidence.

### Shrinkage, confidence, and penalties

For each component, compute effective event count from its mature clusters:
`n_k=(sum a_g)^2/sum(a_g^2)`. Cap further by independently identified underlying
resolution groups. Define `lambda_k=n_k/(n_k+30)` and `u_k=lambda_k*z_k`.
Missing components contribute zero with their original weights retained; never
redistribute their weight to the available flattering metrics.

This is a transparent shrinkage heuristic toward neutral, inspired by a
zero-centered prior with about 30 event equivalents. It is **not** a calibrated
Bayesian posterior. For consistency, use eligible months and six prior-month
equivalents instead of event counts and 30. For drawdown, use the count of events
with valid full mark paths; its shrinkage remains especially approximate.

Let `B=sum(w_k*u_k)`. Define:

- `H=sum(v_g^2)` where `v_g` is each event's fraction of cumulative event capital
  at risk; `P_conc=min(1,sqrt((1/H)/20))`. This measures betting concentration
  within a domain, not a penalty for choosing NFL as a specialty.
- `B_minus` is the same composite recomputed without the largest positive-P&L
  event, retaining original training normalizers. If `B>0`, set
  `P_jack=clip(max(0,B_minus)/B,0,1)`; otherwise `P_jack=1`. No positive event
  means no deletion. This intentionally conservative penalty is stress-tested.
- `P_fresh=2^(-active_domain_days_since_last_trade/90)`. Count days within the
  domain's opportunity season (NFL offseason does not mechanically erase skill);
  retain calendar inactivity as a diagnostic. Unknown opportunity calendars use
  calendar days and disclose this conservative fallback.
- `Q` is verified coverage fraction of prespecified acquisition partitions in the
  declared study window. An unbounded/unknown denominator or unexplained ledger
  mismatch makes Q unknown and the score unavailable, not Q=1. Q is a coverage
  indicator, not a probability that the history is complete.

The displayed score is:

```text
TQS_domain(t) = 50 + 50 * Q * P_fresh * P_conc * P_jack * B
```

It lies in [0,100]; 50 means neutral/insufficient positive evidence, not 50% skill
probability. Missing coverage produces `unavailable`, not a numeric rank. Penalties
shrink negative estimates toward neutral too: they reduce confidence, not assign
punishment points. Preserve B, raw metrics, every multiplier, and missingness.

Report separately `reliability = Q*P_fresh*sum(w_k*lambda_k)` with missing lambdas
zero, effective events, active months, and a 90% event/week block-bootstrap score
interval. This reliability is also a heuristic, not a posterior probability.
Resample correlated component vectors together and recompute penalties. Few
blocks mean an untrustworthy interval; label it insufficient rather than precise.

Initial eligibility for research signals requires at least 30 effective mature
domain events, three eligible months, available C and E, known Q>=0.9, and a
bootstrap lower bound above 50. Publish descriptive metrics below those gates
but abstain from a sharp signal. These thresholds may leave NFL largely unscored;
that is preferable to importing confidence from politics. Comparatively high
scores must also have positive unnormalized outcome edge and CLV; beating a
poor peer cohort alone is insufficient.

Illustration: if B=0.40, Q=0.95, freshness=0.8, concentration=0.7, and jackpot
factor=0.5, TQS=55.32, not 70. Eligibility still depends on event counts,
missingness and interval. A thousand fills in one winning game fail the sample
gate. An NFL newcomer with a high politics score remains NFL-unrated.

### Domain estimates and later Bayesian refinement

Store separate overall, NFL, NBA, politics, crypto, and unknown-domain estimates,
then nested market-type/horizon estimates. Multi-label markets need fractional
attribution summing to one or exclusion when ambiguous; never duplicate evidence.
Overall is a descriptive aggregate of domain components with explicit domain
weights; it is never the fallback for a missing NFL score. Domain volume share
is reported as specialization evidence, not a positive skill component.

V0 borrows no wallet-specific performance across domains. V1/V2 can use a robust
hierarchical model, for example event edge drawn from a Student-t likelihood with
domain and trader-domain effects and event/week dependence. Shrink trader-domain
effects to domain population priors; infer their uncertainty and report posterior
probability of positive excess edge and a credible interval. Any shared trader
effect must earn cross-domain transfer on held-out domain tests; default transfer
is zero. Estimate prior strength and covariance only in training periods. This
can replace arbitrary shrinkage and correlated component weights, but cannot
repair biased cohorts or unavailable historical data.

Known V0 weaknesses include arbitrary weights/floors, redundant return measures,
peer-relative ranks, double conservatism from gates and shrinkage, harsh jackpot
penalties, seasonal drift, missingness correlated with strategy, and treating a
complex marked portfolio with simple statistics. V0 does not prove causal skill.

## A current trade becomes a separate signal

First determine whether the observed activity is a new interpretable directional
inventory increase, a reduction, a hedge, or unknown. Use only as-of inventory.
Do not treat selling YES as buying NO without evidence. V0 abstains on ambiguous
inventory, paired/arbitrage activity, nonbinary outcomes, unresolved mapping,
post-benchmark entries, and stale quotes. Near-certain prices (`p0<0.02` or
`p0>0.98`) are excluded in V0; this deliberately sacrifices possible skill to
avoid obvious-resolution effects. Retain excluded activity in audit statistics.

For eligible pregame activity, use a fixed trailing 60-minute observation window.
Net repeated activity per wallet/market, remove exposure already sold, and use
only the latest coherent directional increase. Define signed `e_i` as its open
capital at risk divided by that wallet's prior median episode capital, clipped
to [-1,1]. No history or zero denominator means abstention. This caps whales and
measures conviction only imperfectly; it is not a wealth estimate.

Let `w_i=max(0,(TQS_domain_i-50)/50)` for eligible traders. Multiply by current
trade quality `j_i`: fresh eligible quote/mapping/ledger gates (0 or 1), times
`2^(-minutes_since_observation/30)`. If price has moved favorably by more than
one current spread since entry, V0 sets j_i=0; later validation should replace
this crude “already incorporated” test. An adverse move is not evidence of a
bargain; it must be evaluated separately. Do not multiply historical reliability
again: TQS already discounts it.

Group wallets with strong past evidence of shared control or repeated timed
copying. Shared direction alone is not linkage proof. For a dependence group,
use its weighted mean signed exposure and maximum member weight, instead of
summing member weights. Fit linkage only from prior observations and report
results with no linkage and aggressive linkage as sensitivities.

```text
W_g = max_i_in_group(w_i*j_i)
E_g = sum_i_in_group(w_i*j_i*e_i) / sum_i_in_group(w_i*j_i)
weighted_exposure = sum_g(W_g*E_g)       # normalized units, not dollars
S = weighted_exposure / sum_g(W_g)     # [-1,1], if denominator > 0
N_eff = (sum_g W_g)^2 / sum_g(W_g^2)
direction = sign(S)
signal_strength = abs(S)
confidence = (1-exp(-N_eff/3)) * abs(S)
```

Empty denominator yields an abstention with zero confidence and null strength;
exact cancellation yields neutral direction and zero strength/confidence. Report
raw wallet count, eligible count, group count and effective count separately.
The confidence formula is a support/agreement heuristic, not probability of
winning. Historical uncertainty is retained on constituent scores; V1 should
propagate score resampling through aggregation and validate confidence bins.
A single trader can produce a strong direction but limited confidence. Store
actual observed dollars separately from normalized weighted exposure.

For a prediction at t, trades must have been received before t, and each trader
weight must come from a snapshot preceding that trade, with the target event
excluded. The contemporaneous market probability remains a required reference.
A signal of +0.8 is **not** an 80% outcome forecast or an order instruction.

## Conceptual contracts (design only)

All derived records include immutable ID, schema/formula version, UTC cutoff,
computed-at time, dependency availability maximum, dataset manifest, code revision,
configuration reference, and explicit missingness/abstention reasons.

| Object / proposed owner | Core contents |
| --- | --- |
| TraderProfile / traders | Public wallet ID, first/last observed, acquisition method, versioned domain activity, optional linkage evidence/confidence; no asserted person identity |
| TraderPerformanceSnapshot / traders | Wallet, window, cutoff, stratum, mature/pending/event/month counts, raw metrics and units, capital/ledger quality, coverage boundaries and component lineage |
| TraderSkillScore / traders | Overall descriptive score, component details, reliability, interval/method, penalties, eligibility, domain score references |
| TraderDomainScore / traders | Domain and market type/horizon, local score and uncertainty, prior/normalizer version, local effective sample, transfer policy, observed specialization share |
| TraderSignal / signals | Wallet, market/outcome, signed inventory change, direction, normalized and actual exposure, trade observation time, historical score reference, current-trade quality, expiry, exclusions |
| SharpTraderSignal / signals | market_id, canonical outcome, direction, signal_strength, confidence, traders_observed, eligible_traders, dependence_groups, effective_traders, weighted_exposure, timestamp, expiry, price reference, component signal IDs |

Public trades belong to `traders`, market observations to `data`, derived evidence
to `signals`, and later feature joins to `features`. Research evaluation remains
separate from strategy/execution. No new universal common-record package or
persistence engine is selected here.

## Required data and current source evidence

Official interfaces checked on 2026-09-09; documentation establishes candidate
fields, not empirical completeness, first availability, or historical accuracy.
No wallet dataset was downloaded or scored for this research.

| Data | Candidate source and evidence | Required audit / gap |
| --- | --- | --- |
| Market/outcome identity, rules, event links | Gamma metadata; [market data overview](https://docs.polymarket.com/market-data/overview) | Include closed markets and versioned taxonomy, game mapping, void/dispute rules; current discovery alone is insufficient |
| Public wallet fills | [Data API trades](https://docs.polymarket.com/api-reference/core/get-trades-for-a-user-or-markets): wallet, side, token, condition, size, price, timestamp, transaction hash | Set takerOnly=false explicitly; test maker semantics and duplicates. Documented offset cap is 10000, with time-window pagination; market/event history has an approximately three-year floor, user requests can request earlier history. Verify boundaries empirically |
| Inventory and cash activity | [User activity](https://docs.polymarket.com/api-reference/core/get-user-activity): trades, splits, merges, redemption, conversion, rewards and funding categories | Deposits/withdrawals are excluded by default even if requested by type; explicitly disable exclusion. Reconcile completeness, transfers, fees and conversions rather than assuming full wealth visibility |
| Position reconciliation | [Closed positions](https://docs.polymarket.com/api-reference/core/get-closed-positions-for-a-user) provides realizedPnl and average price | Default sorting is realized P&L; a first page is biased. Current aggregates are reconciliation evidence only, not historical score inputs |
| Historical token prices | [Price history](https://docs.polymarket.com/api-reference/markets/get-prices-history) | Audit interval/fidelity, missing periods and price meaning. Not a demonstrated historical executable book or complete quote archive |
| Spread, depth, receipt times | CLOB quote/book surfaces in the [overview](https://docs.polymarket.com/market-data/overview) | Need prospective capture or an audited historical archive for CLV freshness, impact and delayed execution; today's book cannot reconstruct yesterday |
| Resolution and accounting truth | Versioned market resolution records plus chain settlement evidence where needed | Verify outcome, payout, first public result time, reorg/correction handling, delayed redemption and voids; closed/end timestamps alone are insufficient |
| Costs and wallet reconciliation | Historical fee/rebate schedules, transaction/log details, token/collateral movements | Current fees cannot backfill old costs; tx hash alone may identify multiple fills, so prefer source fill ID or chain log index and retain collisions |
| NFL context and benchmarks | Historical schedules/results, game state, optional archived sportsbooks/news | Stable game IDs, kickoff availability/revisions, season/week, exact outcome alignment, archive licensing and publication times |

Full wallet equity and historical depth may be unavailable. Report conditional
metrics and abstentions rather than imputing favorable capital or prices. A
prospective capture period may be necessary before credible V1 evaluation.

## Validation and learning roadmap

### V0 — heuristic research scoring

Need a coverage-audited market-first cohort, reconciled ledgers, domain mappings,
marked inventories, mature resolution labels, and historical quotes with time
provenance. Freeze the formula and configuration before viewing held-out results.
Produce component cards, exclusions, intervals and sensitivity reports. Do not
publish a confident leaderboard from a convenience sample.

Synthetic acceptance cases should include: one jackpot vs many independent small
edges; 100 duplicate fills vs one fill; copied wallet groups; politics expert
with no NFL record; open losing inventory; deposits mistaken for profits;
missing/late CLV; delayed result publication; revision arriving after cutoff;
inactive NFL offseason; paired token positions; missing history; and cancellation
of opposite signals. These specify future tests, not tests implemented here.

### V1 — validate historical signals

Add replayable observations at realistic receipt latency, historical executable
quotes/depth/costs, and multiple chronological blocks (preferably multiple NFL
seasons). If history does not support this, collect prospectively; do not relax
time semantics to generate results.

1. Use expanding-window training, later validation, then an untouched final
   period. Keep all markets from one game together; purge overlapping label
   horizons and unresolved events across split boundaries. Fit transforms,
   cohorts, priors and linkage only on earlier available data.
2. Test whether prior score bins predict future consensus-relative outcome edge,
   CLV, and returns, with event/week block intervals. Measure score persistence,
   coverage, abstention rate, and sensitivity to removing the largest winner.
3. At fixed pregame cutoffs, compare market consensus alone, unweighted wallet
   activity, raw-profit ranking, sample-count-only, CLV-only, and full V0 signal.
   Add market momentum/liquidity controls to test whether wallets add information
   already absent from prices. Use equal evaluation opportunities and coverage.
4. Fit a simple probability adjustment only on training/validation data, such as
   `logit(p_hat)=logit(p_market)+beta*signal_signed`, with numerical clipping
   declared. Compare paired out-of-sample Brier/log loss and calibration to the
   market-only model. Evaluate NFL strata separately; show failures and inactive
   cohorts, not only selected winners.
5. Evaluate hypothetical trade economics separately at post-observation bid/ask,
   realistic delay/depth and historical costs. Sweep latency, spread and impact;
   no credit for fills at the observed trader's earlier price. Paper trading
   follows evidence, before any live design.
6. Run ablations of each component/penalty and shrinkage strength; block-permute
   trader identities within domain/time cohorts as a negative control. Keep an
   experiment register and account for multiple comparisons. Reserve the final
   test for one selected specification; estimate required independent sample size
   from pilot variance and a preregistered minimum useful effect.

Promotion requires positive incremental predictive value with a paired 95%
block-bootstrap interval excluding zero on the prespecified primary metric
(e.g. reduction in Brier loss), acceptable calibration, and evidence across more
than one chronological block. Report economic effect size and uncertainty;
statistical significance alone is insufficient. If only trading utility is
claimed, require positive delayed cost-adjusted value under conservative fills
as a separate gate. Insufficient power means inconclusive, not success.

### V2 — learned feature weighting

Need the V1 as-of panel including failed/inactive wallets, matured future labels,
missingness indicators and varied regimes. Replace hand weights with regularized
linear or hierarchical models before complex learners. Learn predictive edge or
probability residuals, not total dollar profit. Include domain interactions,
shrinkage, uncertainty, timing, liquidity and dependence. Use nested chronological
validation for hyperparameters and prior strength; prohibit random fill-level
splits and unconstrained wallet-ID memorization. Compare against frozen V0.

### V3 — ensemble/meta-model feature integration

Need aligned out-of-fold predictions from the NFL baseline and other models,
market consensus, trader signals, uncertainty, coverage and timestamps. Train a
meta-model only on earlier out-of-fold features, with proper scoring losses.
Measure incremental lift over the same ensemble without trader features; control
for duplication of sportsbook/news/momentum information. Monitor drift and
calibration, retain a no-trader fallback, and version retraining. Strategies
consume resulting evidence/probabilities through existing risk boundaries.

## Strongest assumptions and statistical failure modes

The strongest assumptions are adequate observable history, meaningful inventory
reconstruction, a useful pre-entry consensus benchmark, enough independent events,
and persistence of domain-specific edge until our observation time. None is
established by a high score. Shared-control detection and timing quality are
especially uncertain with public data.

Major failure modes: survivorship and winner selection; missing unsuccessful
wallets; cash-flow/basis errors; hidden hedges; heavy tails and one lucky event;
pseudoreplication across fills/games/wallets; price impact confused with information;
late obvious-resolution trades; stale marks concealing drawdown; outcome revisions
or delayed labels leaking backward; current metadata/ranks leaking into cohorts;
multiple testing and optimizer's curse; nonstationarity; selection of easy or
illiquid markets; spread capture/rewards confused with forecasting; and signals
that decay before executable observation. The prescribed controls reduce these
risks but cannot establish causal skill or eliminate unobserved selection.

## Exact next engineering task — proposed, not started

**Build a read-only, versioned trader-history capture and coverage audit for a
fixed, explicitly supplied NFL market/time cohort. Do not implement scoring.**

Inputs: condition/token IDs, independently reviewed game mappings, UTC start/end,
output directory, bounded request budget, and capture configuration. Implement
small normalized public trade/activity/provenance records under `traders`, with
provider I/O under `polymarket` and a simple versioned local manifest boundary.
Use explicit API filters, bounded time-window pagination, raw response hashes,
receipt timestamps, nullable evidenced availability, and append-only revisions.
Capture cohort membership from market participation, then reconcile wallet
activity for that interval; record boundary inventory as known or unknown.

Deliver a coverage report with page/window boundaries, participant counts,
duplicates/collisions, history-floor limits, truncation, gaps, excluded records,
unknown initial inventory and unmatched token/game mappings. Never label complete
unless checks support it; inability to recover a window is an explicit failure.
Keep source payloads in ignored local data and synthetic fixtures tracked.

Acceptance: deterministic offline tests for overlapping pagination, same-timestamp
fills, multi-fill transaction hashes, maker/taker settings, funding filters,
malformed records, UTC validation, late arrivals and revisions, history caps,
partial failures and repeat captures. Replaying a cutoff must exclude later
receipts and corrections. No network on import/default tests, credentials,
scoring, signal integration, order endpoints or execution changes. Update state
and relevant docs when that future task is actually implemented, and run the
repository's prescribed checks. Historical quote capture and scoring are separate
subsequent tasks; neither begins with this research deliverable.
