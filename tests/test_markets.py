"""Synthetic Gamma fixtures and mocked HTTP; no test needs network access."""

import io
import json
import ssl
import unittest
from contextlib import redirect_stderr, redirect_stdout
from copy import deepcopy
from dataclasses import replace
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path
from unittest.mock import Mock, patch
from urllib.error import HTTPError, URLError

from poly_trader.cli import main
from poly_trader.polymarket.client import GammaClient
from poly_trader.polymarket.errors import NormalizationError, ProviderError
from poly_trader.polymarket.normalize import normalize_event, normalize_market
from poly_trader.polymarket.provider import PolymarketProvider
from poly_trader.sports.nfl import nfl_reasons

NOW = datetime(2026, 9, 9, 12, tzinfo=timezone.utc)


def fixture() -> list[dict]:
    return json.loads((Path(__file__).parent / "fixtures/gamma_events.json").read_text())


class NormalizationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.raw = fixture()[0]
        self.event = normalize_event(self.raw)
        self.market = self.raw["markets"][0]

    def normalize(self):
        return normalize_market(self.market, self.event, NOW)

    def test_mapping_and_reference_prices_are_preserved(self) -> None:
        snapshot = self.normalize()
        self.assertEqual(snapshot.market.event_id, self.event.provider_event_id)
        self.assertEqual(snapshot.market.condition_id, "condition-example")
        self.assertEqual(snapshot.market.outcomes[1].order_book_token_id, "token-no-example")
        self.assertEqual(snapshot.outcome_prices, (Decimal("0.62"), Decimal("0.39")))
        self.assertEqual(sum(snapshot.outcome_prices), Decimal("1.01"))
        self.assertEqual(snapshot.liquidity, Decimal("1200.50"))
        self.assertEqual(snapshot.observed_at, NOW)
        self.assertNotEqual(snapshot.source_updated_at, snapshot.observed_at)
        self.assertEqual(snapshot.market.game_starts_at,
                         datetime(2026, 9, 15, tzinfo=timezone.utc))
        self.assertIsNone(snapshot.market.closed_at)

    def test_native_arrays_and_missing_optional_values(self) -> None:
        for key in ("outcomes", "outcomePrices", "clobTokenIds"):
            self.market[key] = json.loads(self.market[key])
        self.market["outcomePrices"] = ["0", "1"]
        self.assertEqual(self.normalize().outcome_prices, (Decimal(0), Decimal(1)))
        for key in ("outcomePrices", "clobTokenIds", "liquidity", "active"):
            del self.market[key]
        snapshot = self.normalize()
        self.assertEqual(snapshot.outcome_prices, (None, None))
        self.assertIsNone(snapshot.market.outcomes[0].order_book_token_id)
        self.assertIsNone(snapshot.active)
        self.assertIsNone(snapshot.liquidity)
        self.market["outcomePrices"] = [None, "0.4"]
        self.assertEqual(self.normalize().outcome_prices, (None, Decimal("0.4")))

    def test_bad_arrays_and_prices_fail_without_guessing(self) -> None:
        for value in ('["0.5"]', '[]', '{}', 'not json',
                      '["NaN", "0.5"]', '["Infinity", "0"]',
                      '[true, "0"]', '["-0.1", "1.1"]', '["1.1", "0"]'):
            with self.subTest(value=value), self.assertRaises(NormalizationError):
                self.market["outcomePrices"] = value
                self.normalize()
        self.market["outcomePrices"] = None
        self.market["clobTokenIds"] = '["only-one"]'
        with self.assertRaises(NormalizationError):
            self.normalize()

    def test_missing_required_fields_and_invalid_types(self) -> None:
        for field, value in (("id", None), ("question", ""), ("outcomes", None),
                             ("active", "false"), ("volume", "NaN")):
            with self.subTest(field=field), self.assertRaises(NormalizationError):
                normalize_market({**self.market, field: value}, self.event, NOW)

    def test_timestamp_rejection_and_clock_awareness(self) -> None:
        for value in ("2026-09-09", "2026-09-09T12:00:00", "yesterday"):
            with self.subTest(value=value), self.assertRaises(NormalizationError):
                normalize_market({**self.market, "updatedAt": value}, self.event, NOW)
        with self.assertRaises(ValueError):
            normalize_market(self.market, self.event, NOW.replace(tzinfo=None))

    def test_domain_timestamps_cannot_be_naive(self) -> None:
        snapshot = self.normalize()
        naive = NOW.replace(tzinfo=None)
        for obj, field in ((snapshot, "source_updated_at"), (snapshot.event, "starts_at"),
                           (snapshot.market, "game_starts_at")):
            with self.subTest(field=field), self.assertRaises(ValueError):
                replace(obj, **{field: naive})

    def test_nfl_classification_evidence_and_ambiguity(self) -> None:
        snapshot = self.normalize()
        self.assertIn("tags", nfl_reasons(snapshot))
        plain = replace(snapshot, event=replace(snapshot.event, title="Sports", tags=(), slug=None))
        self.assertFalse(nfl_reasons(plain))  # Team name alone is ambiguous.
        for title in ("NFL season wins", "National Football League champion", "Super Bowl winner"):
            self.assertTrue(nfl_reasons(replace(plain, market=replace(plain.market, question=title))))
        for title in ("College football champion", "Premier League football", "NFLX stock price"):
            self.assertFalse(nfl_reasons(replace(plain, market=replace(plain.market, question=title))))


class ProviderTests(unittest.TestCase):
    def provider(self, *responses):
        client = Mock(spec=GammaClient)
        client.get.side_effect = responses
        return PolymarketProvider(client, clock=lambda: NOW), client

    def test_pagination_deduplication_and_exhaustion(self) -> None:
        provider, client = self.provider(fixture(), fixture(), [])
        result = provider.discover(page_size=1, max_pages=3)
        self.assertEqual(len(result.snapshots), 1)
        self.assertEqual(result.pages_fetched, 3)
        self.assertFalse(result.scan_limit_reached)
        self.assertEqual([c.args[1]["offset"] for c in client.get.call_args_list], [0, 1, 2])
        self.assertEqual(client.get.call_args.args[1]["closed"], "false")

    def test_nfl_tag_lookup_and_scan_limit(self) -> None:
        provider, client = self.provider({"id": "123"}, fixture())
        result = provider.discover(nfl=True, page_size=1, max_pages=1)
        self.assertTrue(result.scan_limit_reached)
        self.assertEqual(len(result.snapshots), 1)
        self.assertEqual(client.get.call_args.args[1]["tag_id"], "123")
        self.assertEqual(client.get.call_args_list[0].args[0], "/tags/slug/nfl")

    def test_skips_invalid_closed_and_unknown_state_with_diagnostics(self) -> None:
        payload = fixture()
        bad = deepcopy(payload[0]["markets"][0])
        bad["outcomePrices"] = '["NaN", "0.3"]'
        closed = {**payload[0]["markets"][0], "id": "closed", "closed": True}
        unknown = {**payload[0]["markets"][0], "id": "unknown", "active": None}
        payload[0]["markets"].extend([bad, closed, unknown, None])
        payload.extend([None, {"title": "missing id"}])
        provider, _ = self.provider(payload)
        result = provider.discover()
        self.assertEqual(len(result.snapshots), 1)
        self.assertEqual(len(result.warnings), 5)

    def test_empty_and_bad_top_level_responses(self) -> None:
        provider, _ = self.provider([])
        self.assertEqual(provider.discover().snapshots, ())
        for payload in ({"error": "unexpected"}, None):
            provider, _ = self.provider(payload)
            with self.assertRaises(ProviderError):
                provider.discover()
        provider, _ = self.provider({"slug": "nfl"})
        with self.assertRaises(ProviderError):
            provider.discover(nfl=True)

    def test_limits_rejected_before_network(self) -> None:
        provider, client = self.provider()
        for kwargs in ({"page_size": 0}, {"max_pages": 101}):
            with self.assertRaises(ValueError):
                provider.discover(**kwargs)
        client.get.assert_not_called()


class ClientTests(unittest.TestCase):
    @patch("poly_trader.polymarket.client.time.sleep")
    @patch("poly_trader.polymarket.client.urlopen")
    def test_get_retries_transient_errors(self, open_mock, sleep_mock) -> None:
        response = Mock()
        response.__enter__ = Mock(return_value=response)
        response.__exit__ = Mock(return_value=False)
        response.read.return_value = b"[]"
        open_mock.side_effect = [HTTPError("url", 503, "unavailable", {}, None), response]
        self.assertEqual(GammaClient().get("/events", {"limit": 2}), [])
        request = open_mock.call_args.args[0]
        self.assertEqual(request.get_method(), "GET")
        self.assertTrue(request.full_url.endswith("/events?limit=2"))
        self.assertEqual(open_mock.call_args.kwargs["timeout"], 15)
        sleep_mock.assert_called_once_with(0.5)

    @patch("poly_trader.polymarket.client.time.sleep")
    @patch("poly_trader.polymarket.client.urlopen")
    def test_failures_are_bounded_and_understandable(self, open_mock, sleep_mock) -> None:
        open_mock.side_effect = URLError("offline")
        with self.assertRaisesRegex(ProviderError, "after 3 attempts"):
            GammaClient().get("/events", {})
        self.assertEqual(open_mock.call_count, 3)
        open_mock.reset_mock()
        open_mock.side_effect = HTTPError("url", 404, "missing", {}, None)
        with self.assertRaisesRegex(ProviderError, "HTTP 404"):
            GammaClient().get("/events", {})
        self.assertEqual(open_mock.call_count, 1)

    @patch("poly_trader.polymarket.client.urlopen")
    def test_certificate_failure_is_actionable_and_not_retried(self, open_mock) -> None:
        open_mock.side_effect = URLError(ssl.SSLCertVerificationError("untrusted"))
        with self.assertRaisesRegex(ProviderError, "SSL_CERT_FILE"):
            GammaClient().get("/events", {})
        self.assertEqual(open_mock.call_count, 1)

    @patch("poly_trader.polymarket.client.urlopen")
    def test_malformed_json_and_endpoint_allowlist(self, open_mock) -> None:
        open_mock.return_value.__enter__.return_value.read.return_value = b"not json"
        with self.assertRaisesRegex(ProviderError, "valid JSON"):
            GammaClient().get("/events", {})
        with self.assertRaises(ValueError):
            GammaClient().get("/order", {})


class CliTests(unittest.TestCase):
    @patch.dict("os.environ", {}, clear=True)
    @patch("poly_trader.cli.PolymarketProvider")
    def test_output_and_provider_error(self, provider_mock) -> None:
        client = Mock(spec=GammaClient)
        client.get.return_value = fixture()
        result = PolymarketProvider(client, clock=lambda: NOW).discover()
        provider_mock.return_value.discover.return_value = result
        output = io.StringIO()
        with redirect_stdout(output):
            self.assertEqual(main(["markets", "nfl", "--limit", "1"]), 0)
        self.assertIn("62.00%", output.getvalue())
        self.assertIn("not executable quotes", output.getvalue())
        self.assertIn(NOW.isoformat(), output.getvalue())
        provider_mock.return_value.discover.side_effect = ProviderError("network unavailable")
        error = io.StringIO()
        with redirect_stderr(error):
            self.assertEqual(main(["markets", "list"]), 1)
        self.assertIn("Market discovery failed", error.getvalue())
        self.assertNotIn("Traceback", error.getvalue())
