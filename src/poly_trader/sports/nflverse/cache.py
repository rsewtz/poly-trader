"""Append-only local captures: exact bytes plus a manifest, explicit offline replay."""

from dataclasses import asdict
from datetime import datetime
from hashlib import sha256
import json
from pathlib import Path
import platform
from uuid import uuid4

from poly_trader.data.provenance import DataProvenance
from poly_trader.sports.football import Game
from poly_trader.sports.nflverse.client import Capture, NFLDataError, SOURCE, SOURCE_URL
from poly_trader.sports.nflverse.normalize import NORMALIZER_VERSION
from poly_trader.sports.teams import TEAM_MAPPING_VERSION

CACHE_SCHEMA_VERSION = 1


def save_capture(capture: Capture, games: tuple[Game, ...], root: Path) -> Path:
    """Create a new capture; the manifest is the completion marker, written last."""
    directory = root / (capture.provenance.retrieved_at.strftime("%Y%m%dT%H%M%S%fZ")
                        + "-" + uuid4().hex[:12])
    provenance = asdict(capture.provenance)
    for field in ("retrieved_at", "source_observed_at", "available_at"):
        value = provenance[field]
        provenance[field] = value.isoformat() if value is not None else None
    manifest = {
        "cache_schema_version": CACHE_SCHEMA_VERSION,
        "normalizer_version": NORMALIZER_VERSION,
        "team_mapping_version": TEAM_MAPPING_VERSION,
        "python_version": platform.python_version(),
        "source_timezone": "America/New_York",
        "provenance": provenance,
        "attribution": "nflverse contributors; schedules maintained by Lee Sharpe",
        "license": "CC-BY-4.0",
        "license_url": "https://github.com/nflverse/nflverse-data/blob/main/LICENSE.md",
        "normalized_game_count": len(games),
        "seasons": sorted({game.season for game in games}),
        "result_reported_count": sum(game.result is not None for game in games),
    }
    try:
        directory.mkdir(parents=True, exist_ok=False)
        with (directory / "games.csv").open("xb") as handle:
            handle.write(capture.content)
        with (directory / "manifest.json").open("x") as handle:
            json.dump(manifest, handle, indent=2)
            handle.write("\n")
    except OSError as exc:
        raise NFLDataError(f"Cannot save NFL capture under {root}: {exc.strerror}") from exc
    return directory


def load_capture(directory: Path) -> Capture:
    """Never fetch on a cache miss, alter receipt time, or accept silent revisions."""
    try:
        manifest = json.loads((directory / "manifest.json").read_text())
        for field, expected in (
            ("cache_schema_version", CACHE_SCHEMA_VERSION),
            ("normalizer_version", NORMALIZER_VERSION),
            ("team_mapping_version", TEAM_MAPPING_VERSION),
        ):
            if manifest[field] != expected:
                raise ValueError(f"Unsupported {field}; use the matching code version")
        raw = manifest["provenance"]
        if raw["source"] != SOURCE or raw["source_url"] != SOURCE_URL:
            raise ValueError("Unexpected schedule source")
        provenance = DataProvenance(
            source=raw["source"], source_url=raw["source_url"],
            content_sha256=raw["content_sha256"],
            retrieved_at=datetime.fromisoformat(raw["retrieved_at"]),
            source_observed_at=None, available_at=None,
        )
        if raw["source_observed_at"] is not None or raw["available_at"] is not None:
            raise ValueError("Schedule captures cannot assert historical availability")
        content = (directory / "games.csv").read_bytes()
        if sha256(content).hexdigest() != provenance.content_sha256:
            raise ValueError("CSV checksum mismatch")
        return Capture(content, provenance)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise NFLDataError(f"Cannot load NFL capture {directory}: {exc}") from exc
