"""Normalized football identity, schedule, and result records."""

from dataclasses import dataclass
from datetime import date, datetime
from typing import Literal

from poly_trader.data.provenance import DataProvenance

GameType = Literal["regular", "wild_card", "divisional", "conference", "super_bowl"]
GameStatus = Literal["result_reported", "scheduled", "unknown"]


@dataclass(frozen=True)
class Team:
    team_id: str
    # A franchise label, not a claim about its historical city/name.
    name: str


@dataclass(frozen=True)
class GameResult:
    home_score: int
    away_score: int
    completed_at: datetime | None = None

    def __post_init__(self) -> None:
        for score in (self.home_score, self.away_score):
            if type(score) is not int or score < 0:
                raise ValueError("Scores must be nonnegative integers")
        if self.completed_at is not None and self.completed_at.utcoffset() is None:
            raise ValueError("Result completion timestamp must be timezone-aware")


@dataclass(frozen=True)
class Game:
    game_id: str
    provider_game_id: str
    season: int
    week: int
    game_type: GameType
    scheduled_date: date | None
    scheduled_start: datetime | None
    home_team: Team
    away_team: Team
    result: GameResult | None
    status: GameStatus
    venue: str | None
    neutral_site: bool | None
    provenance: DataProvenance

    def __post_init__(self) -> None:
        if self.home_team.team_id == self.away_team.team_id:
            raise ValueError("A team cannot play itself")
        if self.week < 1:
            raise ValueError("Week must be positive")
        if self.scheduled_start is not None and self.scheduled_start.utcoffset() is None:
            raise ValueError("Kickoff timestamp must be timezone-aware")
        if (self.result is not None) != (self.status == "result_reported"):
            raise ValueError("Result and status disagree")
