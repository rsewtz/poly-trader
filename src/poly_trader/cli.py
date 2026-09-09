"""Offline status command. Does not fetch data or submit orders."""

import argparse
from collections.abc import Sequence

from poly_trader.config import Settings


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Poly-Trader foundation status")
    parser.parse_args(argv)
    try:
        settings = Settings.from_env()
    except ValueError as exc:
        parser.error(str(exc))
    print(f"Poly-Trader foundation | mode={settings.execution_mode}")
    print("No data integrations, models, or execution adapters are installed.")
    return 0
