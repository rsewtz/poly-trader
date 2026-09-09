# Poly-Trader

A Python research platform for quantitative prediction-market analysis, beginning
with NFL markets on Polymarket. This repository currently contains architectural
boundaries, documentation, read-only Polymarket discovery, reproducible NFL
schedule/result ingestion, and offline tests.
There is no trained model, backtester, or order executor yet.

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
paper mode. Any other mode is rejected, and no live adapter exists. The status command and tests are offline; explicit `markets` commands read the
public Gamma API without authentication.

Start with [current state](docs/CURRENT_STATE.md), the
[architecture](docs/ARCHITECTURE.md), and the [roadmap](docs/ROADMAP.md).
[AGENTS.md](AGENTS.md) is the compact contributor operating manual.

## Read-only discovery

```sh
poly-trader markets list --limit 10
poly-trader markets nfl --limit 10 --page-size 50 --max-pages 2
```

`--limit` bounds displayed markets, `--page-size` bounds events per request, and
`--max-pages` bounds fetched event pages. Each accepts 1–100. Defaults scan at most
100 events; events may contain many markets. Output reports truncation and skipped
records. NFL discovery resolves the public NFL tag and classifies normalized
metadata; it includes related markets beyond games and is not an exhaustive census.
Prices are Gamma reference probabilities, not executable quotes. See
[the data-source policy](docs/DATA_SOURCES.md) for timestamp and coverage limits.

If Python reports certificate verification failure, configure a trusted CA bundle
for your installation. On this macOS workspace the verified command was:

```sh
SSL_CERT_FILE=/etc/ssl/cert.pem poly-trader markets nfl --page-size 2 --max-pages 1
```

This retains TLS verification. The path is platform-specific; do not disable
certificate verification. Network/response failures produce a concise error and
exit 1; invalid CLI/configuration arguments exit 2. Successful scans, including
empty results or scans with explicit skipped-record warnings, exit 0.

## Historical NFL games

```sh
# Fetch the current nflverse schedule file and save a new capture under data/nfl/.
poly-trader nfl games --season 2024 --week 1
poly-trader nfl games --season 2024 --team KC

# Reuse the capture directory printed by the command; this is strictly offline.
poly-trader nfl games --season 2024 --week 1 --snapshot data/nfl/<capture-id>
```

`--season` is required. `--week` and `--team` are optional; team accepts registered
codes, franchise labels, or stable internal IDs. `--cache-dir <directory>` changes
the location for a new capture and is mutually exclusive with `--snapshot`.
An online query downloads and validates the full source CSV before filtering. New
captures preserve raw bytes plus SHA-256/provenance/version manifests. The default
`data/nfl/` location is ignored by Git. No database or model is required.

The same trusted `SSL_CERT_FILE` setup above applies if your Python installation
needs it. See [data sources](docs/DATA_SOURCES.md) for attribution, 1999+ coverage,
team aliases, and unknown historical availability. `result_reported` means the
provider supplied both scores; it is not an independently verified final whistle.
