# Roadmap

## Version 0 implementation sequence

1. **Read-only Polymarket discovery — completed in Phase 1.** Verified official API documentation;
   see `CURRENT_STATE.md` for implemented scope and limitations. Original target:
   define minimal market/outcome/snapshot contracts, implement bounded HTTP reads
   and NFL filtering/normalization. Test fixtures, pagination, retries, ambiguous
   taxonomy, and timestamp provenance. No order endpoints or credentials required.
2. **Historical NFL ingestion.** Select and verify a source, record terms and
   revision policy, ingest schedules/results with stable team/game identifiers,
   and establish versioned local datasets plus market-to-game matching. Test
   duplicates, reschedules, missing values, and availability semantics.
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

Phase 1 is complete. Remaining tasks are recommendations, not work started in Phase 1.
Each should be a reviewable increment and may need smaller implementation slices.

## Later

Richer models and signals, score distributions, props, ensembles, broader data,
portfolio management, experiment automation, and continuous evaluation follow
measured needs. Live execution requires a separate design and safety review after
paper operation. See `MASTER_PLAN.md` for phase gates.
