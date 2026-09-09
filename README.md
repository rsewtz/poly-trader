# Poly-Trader

A Python research platform for quantitative prediction-market analysis, beginning
with NFL markets on Polymarket. This repository currently contains architectural
boundaries, documentation, an offline status CLI, and foundation tests.
There is no market integration, trained model, backtester, or order executor yet.

## Quick start

Python 3.12 or newer:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
python -m unittest discover -s tests -v
python -m poly_trader
```

The equivalent installed command is `poly-trader`. `make test`, `make check`,
and `make run` are convenience wrappers after installation. `make check` runs
tests and syntax compilation; it is not a linter or type checker. No formatter or
linter is required yet. Use PEP 8 and type hints; add pinned tooling when needed.

There are no runtime dependencies. Editable installation requires setuptools
and may download build tooling. For a source-only, offline check without installing:

```sh
PYTHONPATH=src python3 -m unittest discover -s tests -v
PYTHONPATH=src python3 -m poly_trader
```

Configuration reads process environment variables. `.env.example` documents the
only setting; `.env` is ignored and is not automatically loaded. The default is
paper mode. Any other mode is rejected, and no live adapter exists. Neither the
CLI nor the tests contact external services.

Start with [current state](docs/CURRENT_STATE.md), the
[architecture](docs/ARCHITECTURE.md), and the [roadmap](docs/ROADMAP.md).
[AGENTS.md](AGENTS.md) is the compact contributor operating manual.
