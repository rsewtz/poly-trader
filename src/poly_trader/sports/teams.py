"""Explicit, versioned NFL franchise identity registry for the 1999+ dataset."""

from poly_trader.sports.football import Team

TEAM_MAPPING_VERSION = "1"
# IDs are assigned constants. Never renumber, derive from array position, or reuse.
# Historical relocation aliases share franchise identity, not city identity.
_REGISTRY = (
    ("nfl-team-001", "Arizona Cardinals", ("ARI",)),
    ("nfl-team-002", "Atlanta Falcons", ("ATL",)),
    ("nfl-team-003", "Baltimore Ravens", ("BAL",)),
    ("nfl-team-004", "Buffalo Bills", ("BUF",)),
    ("nfl-team-005", "Carolina Panthers", ("CAR",)),
    ("nfl-team-006", "Chicago Bears", ("CHI",)),
    ("nfl-team-007", "Cincinnati Bengals", ("CIN",)),
    ("nfl-team-008", "Cleveland Browns", ("CLE",)),
    ("nfl-team-009", "Dallas Cowboys", ("DAL",)),
    ("nfl-team-010", "Denver Broncos", ("DEN",)),
    ("nfl-team-011", "Detroit Lions", ("DET",)),
    ("nfl-team-012", "Green Bay Packers", ("GB",)),
    ("nfl-team-013", "Houston Texans", ("HOU",)),
    ("nfl-team-014", "Indianapolis Colts", ("IND",)),
    ("nfl-team-015", "Jacksonville Jaguars", ("JAX", "JAC")),
    ("nfl-team-016", "Kansas City Chiefs", ("KC",)),
    ("nfl-team-017", "Raiders", ("LV", "OAK")),
    ("nfl-team-018", "Chargers", ("LAC", "SD")),
    ("nfl-team-019", "Rams", ("LA", "LAR", "STL")),
    ("nfl-team-020", "Miami Dolphins", ("MIA",)),
    ("nfl-team-021", "Minnesota Vikings", ("MIN",)),
    ("nfl-team-022", "New England Patriots", ("NE",)),
    ("nfl-team-023", "New Orleans Saints", ("NO",)),
    ("nfl-team-024", "New York Giants", ("NYG",)),
    ("nfl-team-025", "New York Jets", ("NYJ",)),
    ("nfl-team-026", "Philadelphia Eagles", ("PHI",)),
    ("nfl-team-027", "Pittsburgh Steelers", ("PIT",)),
    ("nfl-team-028", "San Francisco 49ers", ("SF",)),
    ("nfl-team-029", "Seattle Seahawks", ("SEA",)),
    ("nfl-team-030", "Tampa Bay Buccaneers", ("TB",)),
    ("nfl-team-031", "Tennessee Titans", ("TEN",)),
    ("nfl-team-032", "Washington", ("WAS", "WSH")),
)
TEAMS = tuple(Team(team_id, name) for team_id, name, _ in _REGISTRY)
_ALIASES = {
    alias.casefold(): team
    for team, (_, _, aliases) in zip(TEAMS, _REGISTRY, strict=True)
    for alias in (*aliases, team.team_id, team.name)
}


def normalize_team(value: str) -> Team:
    """Accept only registered codes, franchise labels, or stable internal IDs."""
    try:
        return _ALIASES[value.strip().casefold()]
    except KeyError as exc:
        raise ValueError(f"Unknown NFL team: {value!r}") from exc
