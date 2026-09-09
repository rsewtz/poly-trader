"""Conservative first-pass NFL metadata classification; no team-name guessing."""

import re

from poly_trader.data.markets import MarketSnapshot

_NFL = re.compile(r"\b(?:nfl|national[\s-]+football[\s-]+league|super[\s-]+bowl)\b", re.I)


def nfl_reasons(snapshot: MarketSnapshot) -> tuple[str, ...]:
    """Return inspectable evidence, not a guarantee of NFL game relevance."""
    market, event = snapshot.market, snapshot.event
    fields = {
        "tags": " ".join((*market.tags, *event.tags)),
        "category": " ".join(filter(None, (market.category, event.category))),
        "title": f"{market.question} {event.title}",
        "slug": f"{market.slug or ''} {event.slug or ''}",
    }
    return tuple(name for name, value in fields.items() if _NFL.search(value))
