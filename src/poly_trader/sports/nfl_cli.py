"""Human-readable NFL schedule inspection; explicit capture or offline replay."""

import argparse
from pathlib import Path
import sys

from poly_trader.sports.nflverse.client import NFLDataError
from poly_trader.sports.nflverse.provider import NflverseProvider


def configure_parser(parser: argparse.ArgumentParser) -> None:
    actions = parser.add_subparsers(dest="nfl_action", required=True)
    games = actions.add_parser("games", help="inspect normalized schedules/results")
    games.add_argument("--season", type=int, required=True)
    games.add_argument("--week", type=int)
    games.add_argument("--team", help="registered team code, franchise label, or internal ID")
    source = games.add_mutually_exclusive_group()
    source.add_argument("--snapshot", type=Path, help="replay a capture directory offline")
    source.add_argument("--cache-dir", type=Path, default=Path("data/nfl"),
                        help="save a new raw capture and manifest here (default: data/nfl)")


def run(args: argparse.Namespace) -> int:
    try:
        dataset = NflverseProvider().games(
            season=args.season, week=args.week, team=args.team,
            snapshot=args.snapshot, cache_dir=args.cache_dir,
        )
    except (NFLDataError, ValueError) as exc:
        print(f"NFL data query failed: {exc}", file=sys.stderr)
        return 1
    provenance = dataset.provenance
    print(f"Source: {provenance.source} | retrieved: {provenance.retrieved_at.isoformat()}")
    print(f"Capture: {dataset.capture_path}")
    print(f"SHA-256: {provenance.content_sha256}")
    print("Historical availability and result completion times: unknown.")
    print(f"Found {len(dataset.games)} games for season {args.season}.")
    if not dataset.games:
        print("No games match these filters. Captured seasons: "
              + ", ".join(str(season) for season in dataset.available_seasons))
    for game in dataset.games:
        kickoff = game.scheduled_start.isoformat() if game.scheduled_start else "time unknown"
        score = (f"{game.result.away_score}-{game.result.home_score} (away-home)"
                 if game.result else "scores unavailable")
        print(f"\n{game.game_id}")
        print(f"  Week {game.week} | {game.game_type} | {game.scheduled_date} | {kickoff}")
        print(f"  {game.away_team.name} at {game.home_team.name}: {score}")
        print(f"  {game.status} | neutral={game.neutral_site} | venue={game.venue!r}")
        print(f"  Provider game: {game.provider_game_id}")
    return 0
