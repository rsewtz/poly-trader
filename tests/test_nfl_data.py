"""Synthetic football fixtures; all network calls are mocked in normal tests."""

from contextlib import redirect_stderr, redirect_stdout
from dataclasses import replace
from datetime import datetime, timezone
from hashlib import sha256
import io
import json
from pathlib import Path
import ssl
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch
from urllib.error import HTTPError, URLError

from poly_trader.cli import main
from poly_trader.data.provenance import DataProvenance
from poly_trader.sports.football import GameResult
from poly_trader.sports.nflverse.cache import load_capture, save_capture
from poly_trader.sports.nflverse.client import Capture, NFLDataError, NflverseClient, SOURCE, SOURCE_URL
from poly_trader.sports.nflverse.normalize import normalize_csv, normalize_game
from poly_trader.sports.nflverse.provider import NflverseProvider
from poly_trader.sports.teams import TEAMS, normalize_team

NOW = datetime(2026, 9, 9, 12, tzinfo=timezone.utc)


def capture(content: bytes | None = None) -> Capture:
    if content is None:
        content = (Path(__file__).parent / "fixtures/nflverse_games.csv").read_bytes()
    return Capture(content, DataProvenance(SOURCE, SOURCE_URL, sha256(content).hexdigest(), NOW))


def row(**changes: str) -> dict[str, str]:
    return {
        "game_id": "2024_01_BAL_KC", "season": "2024", "week": "1", "game_type": "REG",
        "gameday": "2024-09-05", "gametime": "20:20", "away_team": "BAL",
        "home_team": "KC", "away_score": "20", "home_score": "27", "location": "Home",
        **changes,
    }


class FootballNormalizationTests(unittest.TestCase):
    def test_normalized_identity_scores_and_provenance(self) -> None:
        raw = capture()
        games = normalize_csv(raw.content, raw.provenance)
        game = next(game for game in games if game.provider_game_id == "2024_01_BAL_KC")
        self.assertEqual(game.game_id, "nfl:2024:regular:01:nfl-team-003:nfl-team-016")
        self.assertEqual(game.home_team, normalize_team("KC"))
        self.assertEqual(game.result, GameResult(home_score=27, away_score=20))
        self.assertEqual(game.scheduled_start, datetime(2024, 9, 6, 0, 20, tzinfo=timezone.utc))
        self.assertEqual(game.provenance.retrieved_at, NOW)
        self.assertIsNone(game.provenance.available_at)
        self.assertIsNone(game.provenance.source_observed_at)
        self.assertIsNone(game.result.completed_at)
        postseason = next(game for game in games if game.game_type == "super_bowl")
        self.assertEqual(postseason.season, 2024)
        self.assertEqual(postseason.scheduled_start, datetime(2025, 2, 9, 23, 30, tzinfo=timezone.utc))
        self.assertTrue(postseason.neutral_site)

    def test_franchise_registry_and_aliases_are_stable(self) -> None:
        self.assertEqual(len(TEAMS), 32)
        self.assertEqual(len({team.team_id for team in TEAMS}), 32)
        self.assertEqual(normalize_team("NE").team_id, "nfl-team-022")
        for aliases in (("OAK", "LV"), ("SD", "LAC"), ("LA", "LAR", "STL"),
                        ("WAS", "WSH"), ("JAC", "JAX")):
            self.assertEqual(len({normalize_team(alias).team_id for alias in aliases}), 1)
        self.assertEqual(normalize_team(" ne "), normalize_team("New England Patriots"))
        self.assertEqual(normalize_team("nfl-team-022"), normalize_team("NE"))
        self.assertNotEqual(normalize_team("BAL"), normalize_team("CLE"))
        with self.assertRaises(ValueError):
            normalize_team("New York")

    def test_identity_survives_date_and_relocation_alias_changes(self) -> None:
        provenance = capture().provenance
        first = normalize_game(row(), provenance)
        later = normalize_game(row(gameday="2024-09-09", gametime="21:00"), provenance)
        self.assertEqual(first.game_id, later.game_id)
        ram = normalize_game(row(game_id="2024_01_LA_KC", away_team="LA"), provenance)
        alias = normalize_game(row(game_id="2024_01_STL_KC", away_team="STL"), provenance)
        self.assertEqual(ram.game_id, alias.game_id)
        with self.assertRaises(NFLDataError):
            normalize_game(row(home_team="BUF"), provenance)

    def test_missing_scores_ties_and_unknown_status(self) -> None:
        raw = capture()
        games = normalize_csv(raw.content, raw.provenance)
        tied = next(game for game in games if game.provider_game_id == "2024_02_LA_SF")
        self.assertEqual(tied.result, GameResult(0, 0))
        self.assertIsNone(tied.venue)
        self.assertEqual(next(game for game in games if game.season == 2026).status, "scheduled")
        past = next(game for game in games if game.season == 2022)
        self.assertEqual(past.status, "unknown")
        self.assertIsNone(past.result)
        missing = normalize_game(row(gametime="NA", home_score="", away_score=""), raw.provenance)
        self.assertIsNone(missing.scheduled_start)
        self.assertIsNotNone(missing.scheduled_date)

    def test_malformed_fields_fail(self) -> None:
        for changes in ({"home_score": "-1"}, {"away_score": "0.5"}, {"home_score": "NaN"},
                        {"away_score": "NA"}, {"week": "0"}, {"game_type": "PRE"},
                        {"game_id": "bogus"}, {"home_team": "UNKNOWN"},
                        {"gameday": "2024-02-30"}, {"gametime": "25:00"},
                        {"gameday": "NA"}, {"location": "somewhere"}):
            with self.subTest(changes=changes), self.assertRaises(NFLDataError):
                normalize_game(row(**changes), capture().provenance)

    def test_future_results_are_rejected_even_without_kickoff_time(self) -> None:
        for clock in ("13:00", "NA"):
            with self.subTest(clock=clock), self.assertRaises(NFLDataError):
                normalize_game(row(game_id="2026_01_BAL_KC", season="2026",
                                   gameday="2026-09-15", gametime=clock), capture().provenance)

    def test_dst_ambiguity_and_nonexistence_are_not_guessed(self) -> None:
        for day, clock in (("2024-11-03", "01:30"), ("2024-03-10", "02:30")):
            with self.subTest(day=day), self.assertRaises(NFLDataError):
                normalize_game(row(gameday=day, gametime=clock), capture().provenance)

    def test_naive_domain_times_and_invalid_scores_rejected(self) -> None:
        with self.assertRaises(ValueError):
            replace(capture().provenance, retrieved_at=NOW.replace(tzinfo=None))
        with self.assertRaises(ValueError):
            GameResult(True, 0)
        game = normalize_game(row(), capture().provenance)
        with self.assertRaises(ValueError):
            replace(game, scheduled_start=NOW.replace(tzinfo=None))

    def test_csv_headers_corruption_duplicates_and_hash(self) -> None:
        raw = capture()
        lines = raw.content.splitlines(keepends=True)
        duplicate = capture(raw.content + lines[1])
        self.assertEqual(len(normalize_csv(duplicate.content, duplicate.provenance)), 5)
        conflict = capture(raw.content + lines[1].replace(b",27,", b",28,"))
        for bad in (capture(b"<html>not a csv</html>"), capture(lines[0]), conflict,
                    capture(raw.content + b"wrong,columns\n"), capture(b"\xff")):
            with self.subTest(content=bad.content[:40]), self.assertRaises(NFLDataError):
                normalize_csv(bad.content, bad.provenance)
        with self.assertRaises(NFLDataError):
            normalize_csv(raw.content + b"\n", raw.provenance)


class FootballCaptureTests(unittest.TestCase):
    def test_roundtrip_preserves_receipt_and_appends_captures(self) -> None:
        raw = capture()
        games = normalize_csv(raw.content, raw.provenance)
        with TemporaryDirectory() as root:
            path = save_capture(raw, games, Path(root))
            another = save_capture(raw, games, Path(root))
            self.assertNotEqual(path, another)
            self.assertEqual(load_capture(path), raw)
            self.assertEqual(normalize_csv(load_capture(path).content, raw.provenance), games)
            manifest = json.loads((path / "manifest.json").read_text())
            self.assertEqual(manifest["normalized_game_count"], 5)
            self.assertEqual(manifest["seasons"], [2022, 2024, 2026])
            self.assertEqual(manifest["license"], "CC-BY-4.0")

    def test_corrupt_missing_and_version_mismatched_cache_fail_offline(self) -> None:
        raw = capture()
        games = normalize_csv(raw.content, raw.provenance)
        with TemporaryDirectory() as root:
            with self.assertRaises(NFLDataError):
                load_capture(Path(root))
            path = save_capture(raw, games, Path(root))
            manifest_path = path / "manifest.json"
            original = manifest_path.read_text()
            manifest = json.loads(original)
            manifest["normalizer_version"] = "future"
            manifest_path.write_text(json.dumps(manifest))
            with self.assertRaisesRegex(NFLDataError, "normalizer_version"):
                load_capture(path)
            manifest_path.write_text(original)
            (path / "games.csv").write_bytes(b"corrupted")
            with self.assertRaisesRegex(NFLDataError, "checksum"):
                load_capture(path)

    def test_provider_filters_and_offline_mode_never_fetches(self) -> None:
        client = Mock(spec=NflverseClient)
        client.fetch.return_value = capture()
        provider = NflverseProvider(client)
        with TemporaryDirectory() as root:
            dataset = provider.games(season=2024, week=1, team="KC", cache_dir=Path(root))
            self.assertEqual(len(dataset.games), 1)
            self.assertEqual(client.fetch.call_count, 1)
            client.fetch.reset_mock()
            replay = provider.games(season=2024, week=1, team="KC", snapshot=dataset.capture_path)
            self.assertEqual(replay, dataset)
            empty = provider.games(season=2025, snapshot=dataset.capture_path)
            self.assertEqual(empty.games, ())
            self.assertEqual(empty.available_seasons, (2022, 2024, 2026))
            with self.assertRaises(NFLDataError):
                provider.games(season=2024, snapshot=Path(root) / "missing")
            client.fetch.assert_not_called()

    def test_invalid_query_or_dataset_does_not_create_capture(self) -> None:
        client = Mock(spec=NflverseClient)
        provider = NflverseProvider(client)
        with self.assertRaises(ValueError):
            provider.games(season=2024, team="unknown")
        client.fetch.assert_not_called()
        client.fetch.return_value = capture(b"bad data")
        with TemporaryDirectory() as root:
            with self.assertRaises(NFLDataError):
                provider.games(season=2024, cache_dir=Path(root))
            self.assertEqual(list(Path(root).iterdir()), [])


class FootballClientTests(unittest.TestCase):
    @patch("poly_trader.sports.nflverse.client.time.sleep")
    @patch("poly_trader.sports.nflverse.client.urlopen")
    def test_transient_retry_get_and_hash(self, open_mock, sleep_mock) -> None:
        response = Mock()
        response.__enter__ = Mock(return_value=response)
        response.__exit__ = Mock(return_value=False)
        response.read.return_value = capture().content
        open_mock.side_effect = [HTTPError("url", 503, "down", {}, None), response]
        result = NflverseClient().fetch()
        self.assertEqual(result.provenance.content_sha256, capture().provenance.content_sha256)
        self.assertEqual(open_mock.call_args.args[0].get_method(), "GET")
        self.assertEqual(open_mock.call_args.args[0].full_url, SOURCE_URL)
        self.assertEqual(open_mock.call_args.kwargs["timeout"], 20)
        self.assertIsNotNone(result.provenance.retrieved_at.utcoffset())
        self.assertIsNone(result.provenance.available_at)
        sleep_mock.assert_called_once_with(0.5)

    @patch("poly_trader.sports.nflverse.client.time.sleep")
    @patch("poly_trader.sports.nflverse.client.urlopen")
    def test_network_http_and_tls_errors(self, open_mock, sleep_mock) -> None:
        for error, calls, message in (
            (URLError("offline"), 3, "3 attempts"),
            (HTTPError("url", 404, "missing", {}, None), 1, "HTTP 404"),
            (URLError(ssl.SSLCertVerificationError("bad cert")), 1, "SSL_CERT_FILE"),
        ):
            with self.subTest(error=error):
                open_mock.reset_mock()
                open_mock.side_effect = error
                with self.assertRaisesRegex(NFLDataError, message):
                    NflverseClient().fetch()
                self.assertEqual(open_mock.call_count, calls)

    @patch("poly_trader.sports.nflverse.client.MAX_BYTES", 10)
    @patch("poly_trader.sports.nflverse.client.urlopen")
    def test_response_size_is_bounded(self, open_mock) -> None:
        open_mock.return_value.__enter__.return_value.read.return_value = b"x" * 11
        with self.assertRaisesRegex(NFLDataError, "limit"):
            NflverseClient().fetch()


class FootballCliTests(unittest.TestCase):
    @patch.dict("os.environ", {}, clear=True)
    @patch("poly_trader.sports.nflverse.provider.NflverseClient.fetch")
    def test_cli_fetch_replay_and_errors(self, fetch_mock) -> None:
        fetch_mock.return_value = capture()
        with TemporaryDirectory() as root:
            output = io.StringIO()
            with redirect_stdout(output):
                code = main(["nfl", "games", "--season", "2024", "--week", "1", "--cache-dir", root])
            self.assertEqual(code, 0)
            self.assertIn("20-27", output.getvalue())
            self.assertIn("completion times: unknown", output.getvalue())
            path = next(Path(root).iterdir())
            fetch_mock.reset_mock()
            with redirect_stdout(io.StringIO()):
                self.assertEqual(main(["nfl", "games", "--season", "2024", "--snapshot", str(path)]), 0)
            fetch_mock.assert_not_called()
            with redirect_stderr(io.StringIO()) as error:
                self.assertEqual(main(["nfl", "games", "--season", "2024", "--snapshot", "missing"]), 1)
            self.assertNotIn("Traceback", error.getvalue())
