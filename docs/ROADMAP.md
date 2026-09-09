# Roadmap

## Version 0 implementation sequence

1. **Read-only Polymarket discovery — completed in Phase 1.** Verified official API documentation;
   see `CURRENT_STATE.md` for implemented scope and limitations. Original target:
   define minimal market/outcome/snapshot contracts, implement bounded HTTP reads
   and NFL filtering/normalization. Test fixtures, pagination, retries, ambiguous
   taxonomy, and timestamp provenance. No order endpoints or credentials required.
2. **Historical NFL ingestion — implemented.** nflverse schedule/result parsing,
   fixed franchise identities, normalized games, provenance, and versioned local
   captures are available. Historical availability is unknown. Market-to-game
   matching remains a separate pending task.
3. **Reproducible baseline pipeline.** Build a deliberately simple probability
   model with explicit point-in-time features, chronological splits, saved run
   metadata, and Brier/log-loss evaluation against simple reference baselines.
   Test cutoff enforcement and isolate fitting from inference.
4. **Probability comparison and paper proposals.** Align outcome definitions,
   compare predictions to contemporaneous executable prices, implement one small
   strategy and risk checks, then a paper execution adapter with explicit fill,
   fee, and exposure assumptions. Test rejection paths and position accounting.
5. **Historical evaluation and initial trader-quality research.** Replay the
   baseline chronologically, report calibration and trading metrics, then analyze
   public wallet history with sample-size/concentration controls. Keep trader
   scores experimental and separate from the baseline until held-out validation.

Discovery and historical NFL ingestion are implemented. Remaining tasks are
recommendations, not work started in the ingestion phase.
Each should be a reviewable increment and may need smaller implementation slices.

## Later

Richer models and signals, score distributions, props, ensembles, broader data,
portfolio management, experiment automation, and continuous evaluation follow
measured needs. Live execution requires a separate design and safety review after
paper operation. See `MASTER_PLAN.md` for phase gates.

## Next three tasks after NFL ingestion

1. Map Polymarket game markets to normalized NFL games and outcomes, with explicit
   ambiguity/non-game rejection and reschedule handling.
2. Define a reproducible point-in-time training dataset contract: frozen capture
   references, chronological splits, result-availability evidence or declared lag
   assumptions, and temporal exclusion tests. Do not infer availability from retrieval.
3. Implement a simple baseline probability pipeline using that dataset contract,
   then evaluate held-out Brier/log loss and calibration.

None of these tasks is implemented by the NFL ingestion milestone.
