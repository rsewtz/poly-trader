# Local data

Raw/intermediate/processed datasets may live here as ingestion is implemented.
Payloads are ignored by Git. Commit small provenance manifests under `experiments/`
and document source, timestamps, coverage, checksums, schema, and usage rights.
See `docs/DATA_SOURCES.md`. Never store credentials in data or manifests.

NFL schedule ingestion writes `nfl/<capture-id>/games.csv` and `manifest.json`.
Keep both files together for checksum-verified offline replay via `--snapshot`.
Refreshes create new directories, retaining earlier receipts and revisions.
Manifests here are ignored along with payloads; link reviewed checksums/capture
references from future experiment definitions when sharing research.
