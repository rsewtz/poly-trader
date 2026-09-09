"""Offline checks of probability and execution-mode boundaries."""

import io
import unittest
from contextlib import redirect_stdout
from datetime import datetime, timezone
from unittest.mock import patch

from poly_trader.cli import main
from poly_trader.config import Settings
from poly_trader.models.prediction import Prediction


class FoundationTests(unittest.TestCase):
    def test_configuration_defaults_to_paper_and_rejects_other_modes(self) -> None:
        self.assertEqual(Settings.from_env({}).execution_mode, "paper")
        self.assertEqual(Settings.from_env({"POLY_TRADER_EXECUTION_MODE": "paper"}), Settings())
        for mode in ("live", "", "Paper", "unknown"):
            with self.subTest(mode=mode), self.assertRaises(ValueError):
                Settings.from_env({"POLY_TRADER_EXECUTION_MODE": mode})
        with self.assertRaises(ValueError):
            Settings(execution_mode="live")  # type: ignore[arg-type]

    def test_status_command_is_paper_by_default(self) -> None:
        output = io.StringIO()
        with patch.dict("os.environ", {}, clear=True), redirect_stdout(output):
            self.assertEqual(main([]), 0)
        self.assertIn("mode=paper", output.getvalue())

    def test_prediction_rejects_invalid_probabilities(self) -> None:
        now = datetime(2026, 9, 1, tzinfo=timezone.utc)
        for probability in (0.0, 0.5, 1.0):
            self.assertEqual(Prediction("m", "o", probability, now, "baseline-v1").probability, probability)
        for probability in (-0.1, 1.1, float("nan"), float("inf")):
            with self.subTest(probability=probability), self.assertRaises(ValueError):
                Prediction("m", "o", probability, now, "baseline-v1")

    def test_prediction_requires_aware_time_and_identifiers(self) -> None:
        with self.assertRaises(ValueError):
            Prediction("m", "o", 0.5, datetime(2026, 9, 1), "baseline-v1")
        now = datetime(2026, 9, 1, tzinfo=timezone.utc)
        for market, outcome, version in (("", "o", "v1"), ("m", " ", "v1"), ("m", "o", "")):
            with self.subTest(ids=(market, outcome, version)), self.assertRaises(ValueError):
                Prediction(market, outcome, 0.5, now, version)


if __name__ == "__main__":
    unittest.main()
