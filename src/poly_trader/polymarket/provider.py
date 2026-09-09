"""Application-facing discovery returns normalized records, never Gamma JSON."""

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime, timezone

from poly_trader.data.markets import MarketSnapshot
from poly_trader.polymarket.client import GammaClient
from poly_trader.polymarket.errors import NormalizationError, ProviderError
from poly_trader.polymarket.normalize import identifier, normalize_event, normalize_market
from poly_trader.sports.nfl import nfl_reasons


@dataclass(frozen=True)
class DiscoveryResult:
    snapshots: tuple[MarketSnapshot, ...]
    warnings: tuple[str, ...]
    pages_fetched: int
    scan_limit_reached: bool


class PolymarketProvider:
    def __init__(
        self, client: GammaClient | None = None,
        *, clock: Callable[[], datetime] | None = None,
    ) -> None:
        self._client = client if client is not None else GammaClient()
        self._clock = clock if clock is not None else lambda: datetime.now(timezone.utc)

    def discover(
        self, *, nfl: bool = False, page_size: int = 50, max_pages: int = 2,
    ) -> DiscoveryResult:
        """Scan active/open event markets; a bounded scan is not a full census."""
        if not 1 <= page_size <= 100 or not 1 <= max_pages <= 100:
            raise ValueError("page_size and max_pages must each be between 1 and 100")
        params: dict[str, str | int] = {
            "active": "true", "closed": "false", "limit": page_size,
            "order": "id", "ascending": "true",
        }
        if nfl:
            tag = self._client.get("/tags/slug/nfl", {})
            if not isinstance(tag, dict):
                raise ProviderError("Gamma NFL tag: expected object")
            params["tag_id"] = identifier(tag.get("id"), "NFL tag.id")
        snapshots: list[MarketSnapshot] = []
        warnings: list[str] = []
        seen: set[tuple[str, str]] = set()
        for page in range(max_pages):
            payload = self._client.get("/events", {**params, "offset": page * page_size})
            observed_at = self._clock()
            if observed_at.utcoffset() is None:
                raise ValueError("Discovery clock must return timezone-aware timestamps")
            if not isinstance(payload, list):
                raise ProviderError("Gamma /events: expected a JSON array")
            for index, raw_event in enumerate(payload):
                context = f"page {page + 1}, event {index + 1}"
                try:
                    if not isinstance(raw_event, dict):
                        raise NormalizationError("expected event object")
                    event = normalize_event(raw_event)
                    context = f"event {event.provider_event_id}"
                    markets = raw_event.get("markets")
                    if not isinstance(markets, list):
                        raise NormalizationError("markets: expected array")
                except NormalizationError as exc:
                    warnings.append(f"Skipped {context}: {exc}")
                    continue
                for index, raw_market in enumerate(markets):
                    try:
                        if not isinstance(raw_market, dict):
                            raise NormalizationError("expected market object")
                        snapshot = normalize_market(raw_market, event, observed_at)
                    except NormalizationError as exc:
                        warnings.append(f"Skipped {context}, market {index + 1}: {exc}")
                        continue
                    # Event-level filters do not guarantee every nested market is open.
                    if snapshot.active is not True or snapshot.closed is not False:
                        if snapshot.active is None or snapshot.closed is None:
                            warnings.append(
                                f"Excluded market {snapshot.market.provider_market_id}: "
                                "active/closed state unknown"
                            )
                        continue
                    if nfl and not nfl_reasons(snapshot):
                        warnings.append(
                            f"Excluded market {snapshot.market.provider_market_id}: "
                            "NFL tag query returned no recognizable NFL metadata"
                        )
                        continue
                    key = (event.provider_event_id, snapshot.market.provider_market_id)
                    if key not in seen:
                        seen.add(key)
                        snapshots.append(snapshot)
            if len(payload) < page_size:
                return DiscoveryResult(tuple(snapshots), tuple(warnings), page + 1, False)
        return DiscoveryResult(tuple(snapshots), tuple(warnings), max_pages, True)
