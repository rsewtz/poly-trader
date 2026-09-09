"""Gamma JSON ends here. Reject ambiguous mappings rather than repair prices."""

import json
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from typing import Any

from poly_trader.data.markets import Event, Market, MarketSnapshot, Outcome
from poly_trader.polymarket.errors import NormalizationError


def text(value: Any, field: str, *, required: bool = False) -> str | None:
    if value is None or value == "":
        if required:
            raise NormalizationError(f"{field}: required value missing")
        return None
    if not isinstance(value, str) or not value.strip():
        raise NormalizationError(f"{field}: expected nonempty text")
    return value


def required_text(value: Any, field: str) -> str:
    result = text(value, field, required=True)
    assert result is not None
    return result


def identifier(value: Any, field: str) -> str:
    if isinstance(value, int) and not isinstance(value, bool):
        value = str(value)
    result = text(value, field, required=True)
    assert result is not None
    return result


def timestamp(value: Any, field: str) -> datetime | None:
    value = text(value, field)
    if value is None:
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if parsed.utcoffset() is None:
            raise ValueError("missing timezone")
        return parsed.astimezone(timezone.utc)
    except ValueError as exc:
        raise NormalizationError(f"{field}: expected a timezone-aware ISO timestamp") from exc


def number(value: Any, field: str, *, price: bool = False) -> Decimal | None:
    if value is None or value == "":
        return None
    if isinstance(value, bool) or not isinstance(value, (str, int, float, Decimal)):
        raise NormalizationError(f"{field}: expected numeric value")
    try:
        result = Decimal(str(value))
    except InvalidOperation as exc:
        raise NormalizationError(f"{field}: invalid number") from exc
    if not result.is_finite() or result < 0 or (price and result > 1):
        raise NormalizationError(f"{field}: number outside valid range")
    return result


def boolean(value: Any, field: str) -> bool | None:
    if value is not None and not isinstance(value, bool):
        raise NormalizationError(f"{field}: expected boolean or null")
    return value


def array(value: Any, field: str) -> list[Any] | None:
    if value is None or value == "":
        return None
    if isinstance(value, str):
        try:
            value = json.loads(value)
        except ValueError as exc:
            raise NormalizationError(f"{field}: invalid JSON array") from exc
    if not isinstance(value, list):
        raise NormalizationError(f"{field}: expected array")
    return value


def tags(raw: dict[str, Any]) -> tuple[str, ...]:
    result: list[str] = []
    for tag in array(raw.get("tags"), "tags") or []:
        if not isinstance(tag, dict):
            raise NormalizationError("tags: expected objects")
        for field in ("slug", "label"):
            value = text(tag.get(field), f"tag.{field}")
            if value and value not in result:
                result.append(value)
    return tuple(result)


def normalize_event(raw: dict[str, Any]) -> Event:
    return Event(
        provider="polymarket",
        provider_event_id=identifier(raw.get("id"), "event.id"),
        title=required_text(raw.get("title"), "event.title"),
        slug=text(raw.get("slug"), "event.slug"),
        description=text(raw.get("description"), "event.description"),
        tags=tags(raw), category=text(raw.get("category"), "event.category"),
        starts_at=timestamp(raw.get("startDate"), "event.startDate"),
        ends_at=timestamp(raw.get("endDate"), "event.endDate"),
    )


def normalize_market(
    raw: dict[str, Any], event: Event, observed_at: datetime,
) -> MarketSnapshot:
    labels = array(raw.get("outcomes"), "outcomes")
    if not labels:
        raise NormalizationError("outcomes: required nonempty array missing")
    prices = array(raw.get("outcomePrices"), "outcomePrices")
    tokens = array(raw.get("clobTokenIds"), "clobTokenIds")
    for values, name in ((prices, "outcomePrices"), (tokens, "clobTokenIds")):
        if values is not None and len(values) != len(labels):
            raise NormalizationError(f"{name}: length differs from outcomes")
    outcomes = tuple(
        Outcome(i, required_text(label, "outcome label"),
                identifier(tokens[i], "token id") if tokens and tokens[i] is not None else None)
        for i, label in enumerate(labels)
    )
    market = Market(
        provider="polymarket",
        provider_market_id=identifier(raw.get("id"), "market.id"),
        event_id=event.provider_event_id,
        question=required_text(raw.get("question"), "market.question"),
        slug=text(raw.get("slug"), "slug"),
        description=text(raw.get("description"), "description"),
        outcomes=outcomes,
        condition_id=text(raw.get("conditionId"), "conditionId"),
        question_id=text(raw.get("questionID"), "questionID"),
        tags=tags(raw), category=text(raw.get("category"), "category"),
        starts_at=timestamp(raw.get("startDate"), "startDate"),
        ends_at=timestamp(raw.get("endDate"), "endDate"),
        game_starts_at=timestamp(raw.get("gameStartTime"), "gameStartTime"),
        closed_at=timestamp(raw.get("closedTime"), "closedTime"),
        order_book_enabled=boolean(raw.get("enableOrderBook"), "enableOrderBook"),
    )
    return MarketSnapshot(
        market=market, event=event,
        observed_at=observed_at.astimezone(timezone.utc) if observed_at.utcoffset() is not None else observed_at,
        source_updated_at=timestamp(raw.get("updatedAt"), "updatedAt"),
        outcome_prices=tuple(number(p, "outcomePrices", price=True)
                             for p in (prices if prices is not None else [None] * len(labels))),
        active=boolean(raw.get("active"), "active"),
        closed=boolean(raw.get("closed"), "closed"),
        liquidity=number(raw.get("liquidity"), "liquidity"),
        volume=number(raw.get("volume"), "volume"),
    )
