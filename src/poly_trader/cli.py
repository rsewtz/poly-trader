"""Status and explicit read-only market discovery commands."""

import argparse
import sys
from collections.abc import Sequence

from poly_trader.config import Settings
from poly_trader.polymarket.errors import ProviderError
from poly_trader.polymarket.provider import PolymarketProvider
from poly_trader.sports.nfl import nfl_reasons
from poly_trader.sports import nfl_cli


def _bounded_int(value: str) -> int:
    try:
        number = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("expected an integer") from exc
    if not 1 <= number <= 100:
        raise argparse.ArgumentTypeError("must be between 1 and 100")
    return number


def _display(value: object) -> str:
    # Upstream text should not inject terminal control sequences or new lines.
    return " ".join("".join(c if c.isprintable() else " " for c in str(value)).split())


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Poly-Trader research tools")
    commands = parser.add_subparsers(dest="command")
    markets = commands.add_parser("markets", help="read public current market metadata")
    actions = markets.add_subparsers(dest="action", required=True)
    for action in ("list", "nfl"):
        command = actions.add_parser(action, help=f"discover {'likely NFL' if action == 'nfl' else 'active'} markets")
        command.add_argument("--limit", type=_bounded_int, default=10,
                             help="maximum displayed markets (default: 10)")
        command.add_argument("--page-size", type=_bounded_int, default=50,
                             help="events per request (default: 50)")
        command.add_argument("--max-pages", type=_bounded_int, default=2,
                             help="maximum event pages fetched (default: 2)")
    nfl_cli.configure_parser(commands.add_parser("nfl", help="historical NFL schedules/results"))
    args = parser.parse_args(argv)
    try:
        settings = Settings.from_env()
    except ValueError as exc:
        parser.error(str(exc))
    if args.command is None:
        print(f"Poly-Trader | mode={settings.execution_mode}")
        print("Read-only discovery: poly-trader markets list | poly-trader markets nfl")
        return 0
    if args.command == "nfl":
        return nfl_cli.run(args)
    try:
        result = PolymarketProvider().discover(
            nfl=args.action == "nfl", page_size=args.page_size, max_pages=args.max_pages,
        )
    except ProviderError as exc:
        print(f"Market discovery failed: {_display(exc)}", file=sys.stderr)
        return 1
    print(f"Found {len(result.snapshots)} active/open markets in {result.pages_fetched} event page(s).")
    print("Gamma reference probabilities; not executable quotes. Current observations only.")
    if not result.snapshots:
        print("No matching markets found in the scanned events.")
    for snapshot in result.snapshots[:args.limit]:
        market = snapshot.market
        print(f"\n[{_display(market.provider_market_id)}] {_display(market.question)}")
        print(f"  Event {_display(market.event_id)}: {_display(snapshot.event.title)}")
        print(f"  Slug: {_display(market.slug or 'unavailable')}")
        print(f"  Observed: {snapshot.observed_at.isoformat()} | active={snapshot.active} closed={snapshot.closed}")
        print(f"  Liquidity: {snapshot.liquidity} | volume: {snapshot.volume}")
        print(f"  Condition: {_display(market.condition_id or 'unavailable')}")
        for outcome, price in zip(market.outcomes, snapshot.outcome_prices, strict=True):
            formatted = "unavailable" if price is None else f"{price} ({price:.2%})"
            print(f"  {_display(outcome.label)}: {formatted} | token={_display(outcome.order_book_token_id or 'unavailable')}")
        reasons = nfl_reasons(snapshot)
        if reasons:
            print(f"  Likely NFL evidence: {', '.join(reasons)}")
    if len(result.snapshots) > args.limit:
        print(f"\nDisplay limited to {args.limit}; increase --limit to show more.")
    if result.scan_limit_reached:
        print("Scan limit reached; more events may exist. Increase --max-pages to scan further.")
    for warning in result.warnings:
        print(f"Warning: {_display(warning)}", file=sys.stderr)
    return 0
