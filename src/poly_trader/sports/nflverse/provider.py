"""Application-facing football data access; provider CSV is never returned."""

from dataclasses import dataclass
from pathlib import Path

from poly_trader.data.provenance import DataProvenance
from poly_trader.sports.football import Game
from poly_trader.sports.nflverse.cache import load_capture, save_capture
from poly_trader.sports.nflverse.client import NflverseClient
from poly_trader.sports.nflverse.normalize import normalize_csv
from poly_trader.sports.teams import normalize_team


@dataclass(frozen=True)
class GameDataset:
    games: tuple[Game, ...]
    provenance: DataProvenance
    capture_path: Path
    available_seasons: tuple[int, ...]


class NflverseProvider:
    def __init__(self, client: NflverseClient | None = None) -> None:
        self._client = client if client is not None else NflverseClient()

    def games(
        self, *, season: int, week: int | None = None, team: str | None = None,
        snapshot: Path | None = None, cache_dir: Path = Path("data/nfl"),
    ) -> GameDataset:
        if not 1999 <= season <= 9999 or (week is not None and not 1 <= week <= 25):
            raise ValueError("Expected season >= 1999 and week between 1 and 25")
        team_id = normalize_team(team).team_id if team is not None else None
        capture = load_capture(snapshot) if snapshot is not None else self._client.fetch()
        all_games = normalize_csv(capture.content, capture.provenance)
        capture_path = snapshot if snapshot is not None else save_capture(capture, all_games, cache_dir)
        selected = tuple(
            game for game in all_games
            if game.season == season and (week is None or game.week == week)
            and (team_id is None or team_id in (game.home_team.team_id, game.away_team.team_id))
        )
        return GameDataset(selected, capture.provenance, capture_path,
                           tuple(sorted({game.season for game in all_games})))
