"""Strict schedule CSV normalization. No odds/weather/statistics become features."""

import csv
from datetime import date, datetime, timezone
from io import StringIO
from hashlib import sha256
import re
from zoneinfo import ZoneInfo

from poly_trader.data.provenance import DataProvenance
from poly_trader.sports.football import Game, GameResult, GameStatus, GameType
from poly_trader.sports.nflverse.client import NFLDataError
from poly_trader.sports.teams import normalize_team

NORMALIZER_VERSION = "1"
_TYPES: dict[str, GameType] = {
    "REG": "regular", "WC": "wild_card", "DIV": "divisional",
    "CON": "conference", "SB": "super_bowl",
}
_REQUIRED = {
    "game_id", "season", "week", "game_type", "gameday", "gametime",
    "home_team", "away_team", "home_score", "away_score",
}


def _optional(value: str | None) -> str | None:
    if value is None or value.strip() in ("", "NA"):
        return None
    return value.strip()


def _integer(value: str | None, field: str, *, optional: bool = False) -> int | None:
    value = _optional(value)
    if value is None and optional:
        return None
    if value is None or not re.fullmatch(r"\d+", value):
        raise ValueError(f"{field}: expected a nonnegative integer")
    return int(value)


def _kickoff(day: date | None, value: str | None) -> datetime | None:
    value = _optional(value)
    if value is None:
        return None
    if day is None or not re.fullmatch(r"\d{2}:\d{2}", value):
        raise ValueError("gametime requires a date and HH:MM Eastern time")
    naive = datetime.combine(day, datetime.strptime(value, "%H:%M").time())
    zone = ZoneInfo("America/New_York")
    # Reject nonexistent/ambiguous local clock times rather than guessing a fold.
    possibilities = {
        naive.replace(tzinfo=zone, fold=fold).astimezone(timezone.utc)
        for fold in (0, 1)
        if naive.replace(tzinfo=zone, fold=fold).astimezone(timezone.utc)
        .astimezone(zone).replace(tzinfo=None) == naive
    }
    if len(possibilities) != 1:
        raise ValueError("gametime is ambiguous or nonexistent in America/New_York")
    return possibilities.pop()


def normalize_game(row: dict[str, str], provenance: DataProvenance) -> Game:
    """Normalize a single source row; supplied bad values fail, never imputed."""
    try:
        season = _integer(row.get("season"), "season")
        week = _integer(row.get("week"), "week")
        assert season is not None and week is not None
        if not 1999 <= season <= 9999 or not 1 <= week <= 25:
            raise ValueError("season/week outside supported 1999+ schedule range")
        game_type = _TYPES[row["game_type"]]
        home, away = normalize_team(row["home_team"]), normalize_team(row["away_team"])
        provider_id = row["game_id"]
        match = re.fullmatch(r"(\d{4})_(\d{2})_([A-Z]+)_([A-Z]+)", provider_id)
        if not match:
            raise ValueError("game_id does not match the documented source format")
        year, source_week, away_code, home_code = match.groups()
        if (int(year), int(source_week), normalize_team(away_code), normalize_team(home_code)) != (
            season, week, away, home
        ):
            raise ValueError("game_id conflicts with season/week/teams")
        day_text = _optional(row.get("gameday"))
        if day_text is not None and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", day_text):
            raise ValueError("gameday: expected YYYY-MM-DD")
        day = date.fromisoformat(day_text) if day_text is not None else None
        if day is not None and day.year not in (season, season + 1):
            raise ValueError("gameday conflicts with the season year")
        kickoff = _kickoff(day, row.get("gametime"))
        home_score = _integer(row.get("home_score"), "home_score", optional=True)
        away_score = _integer(row.get("away_score"), "away_score", optional=True)
        if (home_score is None) != (away_score is None):
            raise ValueError("partial score: both scores must be present or missing")
        result = None
        if home_score is not None and away_score is not None:
            future_date = day is not None and day > provenance.retrieved_at.astimezone(
                ZoneInfo("America/New_York")
            ).date()
            if future_date or (kickoff is not None and kickoff > provenance.retrieved_at):
                raise ValueError("reported scores precede scheduled kickoff")
            result = GameResult(home_score=home_score, away_score=away_score)
        status: GameStatus = "result_reported" if result is not None else "unknown"
        if result is None and kickoff is not None and kickoff > provenance.retrieved_at:
            status = "scheduled"
        location = _optional(row.get("location"))
        if location not in (None, "Home", "Neutral"):
            raise ValueError("location: expected Home, Neutral, or missing")
        return Game(
            game_id=f"nfl:{season}:{game_type}:{week:02d}:{away.team_id}:{home.team_id}",
            provider_game_id=provider_id, season=season, week=week, game_type=game_type,
            scheduled_date=day, scheduled_start=kickoff, home_team=home, away_team=away,
            result=result, status=status, venue=_optional(row.get("stadium")),
            neutral_site=None if location is None else location == "Neutral",
            provenance=provenance,
        )
    except (ValueError, KeyError) as exc:
        raise NFLDataError(f"Game {row.get('game_id', '(missing)')}: {exc}") from exc


def normalize_csv(content: bytes, provenance: DataProvenance) -> tuple[Game, ...]:
    """Validate the whole capture; reject partial/corrupt datasets and conflicts."""
    if sha256(content).hexdigest() != provenance.content_sha256:
        raise NFLDataError("CSV checksum does not match provenance")
    try:
        reader = csv.DictReader(StringIO(content.decode("utf-8-sig")), strict=True)
        fields = reader.fieldnames
        if not fields or len(set(fields)) != len(fields) or not _REQUIRED.issubset(fields):
            raise NFLDataError("NFL CSV is missing required columns or has duplicate headers")
        games: dict[str, Game] = {}
        provider_ids: dict[str, str] = {}
        for line, row in enumerate(reader, start=2):
            if None in row or any(value is None for value in row.values()):
                raise NFLDataError(f"NFL CSV row {line}: wrong number of columns")
            game = normalize_game(row, provenance)
            if game.game_id in games and games[game.game_id] != game:
                raise NFLDataError(f"Conflicting duplicate game: {game.game_id}")
            if game.provider_game_id in provider_ids and provider_ids[game.provider_game_id] != game.game_id:
                raise NFLDataError(f"Conflicting provider game ID: {game.provider_game_id}")
            games[game.game_id] = game
            provider_ids[game.provider_game_id] = game.game_id
        if not games:
            raise NFLDataError("NFL CSV contains no game records")
        return tuple(sorted(games.values(), key=lambda g: (g.season, g.week, g.game_id)))
    except (UnicodeError, csv.Error) as exc:
        raise NFLDataError("NFL schedules response is not valid UTF-8 CSV") from exc
