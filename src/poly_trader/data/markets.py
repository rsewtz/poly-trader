"""Provider-neutral observations; current retrieval is not historical availability."""

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal


def _aware(*values: datetime | None) -> None:
    if any(value is not None and value.utcoffset() is None for value in values):
        raise ValueError("Timestamps must be timezone-aware")


@dataclass(frozen=True)
class Event:
    provider: str
    provider_event_id: str
    title: str
    slug: str | None
    description: str | None
    tags: tuple[str, ...]
    category: str | None
    starts_at: datetime | None
    ends_at: datetime | None

    def __post_init__(self) -> None:
        _aware(self.starts_at, self.ends_at)


@dataclass(frozen=True)
class Outcome:
    index: int
    label: str
    order_book_token_id: str | None


@dataclass(frozen=True)
class Market:
    provider: str
    provider_market_id: str
    event_id: str
    question: str
    slug: str | None
    description: str | None
    outcomes: tuple[Outcome, ...]
    condition_id: str | None
    question_id: str | None
    tags: tuple[str, ...]
    category: str | None
    starts_at: datetime | None
    ends_at: datetime | None
    game_starts_at: datetime | None
    closed_at: datetime | None
    order_book_enabled: bool | None

    def __post_init__(self) -> None:
        _aware(self.starts_at, self.ends_at, self.game_starts_at, self.closed_at)


@dataclass(frozen=True)
class MarketSnapshot:
    market: Market
    event: Event
    observed_at: datetime
    source_updated_at: datetime | None
    # Aligned to market.outcomes; missing prices remain None, never inferred.
    outcome_prices: tuple[Decimal | None, ...]
    active: bool | None
    closed: bool | None
    liquidity: Decimal | None
    volume: Decimal | None
    price_source: str = "gamma.outcomePrices"

    def __post_init__(self) -> None:
        _aware(self.observed_at, self.source_updated_at)
        if len(self.outcome_prices) != len(self.market.outcomes):
            raise ValueError("Prices must align with outcomes")
        for price in self.outcome_prices:
            if price is not None and (not price.is_finite() or not 0 <= price <= 1):
                raise ValueError("Prices must be finite and in [0, 1]")
