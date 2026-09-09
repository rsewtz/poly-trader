# Modeling and reproducible experiments

Models estimate probabilities, not order sizes or trades. The current
`Prediction` record identifies a market outcome, probability, aware prediction
timestamp, and model version. It validates finite [0, 1] probabilities and required
identifiers; it does not enforce upstream temporal correctness or multi-outcome
normalization. Those checks belong in future pipelines.

The first baseline should be simple enough to audit. Select it after data coverage
is known; no NFL model or fitting interface is implemented yet. Future score and
prop distributions should use explicit contracts rather than overloading the
single-outcome probability object. Multiple models may share a small prediction
protocol without sharing fitting implementations.

## Time-safe research

- Freeze the prediction cutoff and use only features available by that cutoff.
- Fit transforms, imputers, encoders, and models on training data only.
- Use chronological train/validation/test periods or walk-forward evaluation.
  Keep related observations from the same event together across splits.
- Tune on validation data; reserve a final held-out period. Record experiments to
  expose repeated selection and avoid presenting the best run as unbiased evidence.
- Record uncertainty, missingness, identity matching, and market resolution rules.
- Evaluate Brier score, log loss (document numerical clipping), calibration, and
  accuracy against simple baselines. Trading returns are a separate assessment.

## Run manifest convention

Each future experiment definition in `experiments/` should declare dataset manifest
references/checksums, cutoff/split policy, feature definitions, model and strategy
parameters, seed, and evaluation configuration. Each run should save a unique run
ID, code revision and dirty-state details, interpreter/dependency versions,
resolved configuration, dataset versions, model version, start/end time, and output
paths under `results/<run-id>/`. Fitted models belong in `artifacts/<run-id>/`.
Seeds do not guarantee bitwise reproducibility across platforms; record environment
and nondeterministic components. A lockfile/environment snapshot should be added
when research dependencies are selected, before claiming reproducible model runs.

Notebooks explore; reusable transformations, training, and evaluation live in
`src/`. Clear sensitive/large notebook outputs before committing.

## NFL ingestion dependency now available

Use `NflverseProvider.games(season=..., snapshot=Path(...))` to obtain normalized
football records from an explicit saved capture. Reusable modeling code must consume
Game/GameResult and DataProvenance, not parse the raw CSV. Record capture checksum,
normalizer/team-map versions, and code revision in the experiment definition.

Scores in a current historical dataset can supply labels, but rolling features from
past game results still need a documented availability policy. Neither scheduled
kickoff nor today's retrieval establishes when a score/revision was public. Source
availability and completion timestamps are currently unknown. Do not infer that a
row was available at a cutoff simply because its game date precedes that cutoff.
No baseline or feature pipeline has been implemented in this ingestion phase.
