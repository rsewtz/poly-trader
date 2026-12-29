# Poly-Trader

A Python research tool for sports prediction markets, starting with NFL markets on Polymarket. It has no runtime dependencies and 38 offline tests.

> **Status: on hold.** The data layer works. There is no prediction model, backtester or trading yet, and the code cannot place orders.

## What works today

- **Market discovery:** finds and lists open Polymarket markets, including NFL ones, through the public read-only API. It relies on Polymarket's own NFL tag, so some celebrity markets show up too.
- **NFL data:** downloads schedules and results since 1999 from [nflverse](https://github.com/nflverse), then normalizes teams, scores and kickoff times.
- **Reproducible snapshots:** every NFL download is saved with a SHA-256 hash and its source details, so a query can be replayed offline.

## Try it

You need Python 3.12 or newer.

```sh
python3 -m venv .venv && source .venv/bin/activate
pip install -e .

poly-trader markets nfl --limit 10
poly-trader nfl games --season 2024 --week 1
python -m unittest discover -s tests -v
```

The [usage guide](docs/USAGE.md) covers every option and the macOS certificate fix.

## Design choices

- **Time is recorded.** Records keep the time they were fetched, a first step toward backtests that don't use future data.
- **Bad data fails loudly.** Conflicting rows, corrupt snapshots and ambiguous kickoff times raise errors instead of being guessed.
- **Paper mode only.** Any other mode is rejected at startup.
- **Separate jobs.** Models predict, strategies propose, risk approves and execution acts. The [architecture notes](docs/ARCHITECTURE.md) explain the split, and most of those later parts are still empty.

## If I pick it back up

1. Match Polymarket markets to specific NFL games.
2. Build a point-in-time training dataset.
3. Test a simple baseline model on held-out seasons.

## AI use

I built this with Codex as a coding assistant. I chose the scope, the paper-only limit and the order of the work.
