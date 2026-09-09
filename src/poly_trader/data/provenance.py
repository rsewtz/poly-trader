"""Source lineage without equating retrieval to historical availability."""

from dataclasses import dataclass
from datetime import datetime
import re


@dataclass(frozen=True)
class DataProvenance:
    source: str
    source_url: str
    content_sha256: str
    retrieved_at: datetime
    # Provider observation/publication times, only when evidenced by the source.
    source_observed_at: datetime | None = None
    available_at: datetime | None = None

    def __post_init__(self) -> None:
        if not re.fullmatch(r"[0-9a-f]{64}", self.content_sha256):
            raise ValueError("Expected a SHA-256 content digest")
        for value in (self.retrieved_at, self.source_observed_at, self.available_at):
            if value is not None and value.utcoffset() is None:
                raise ValueError("Provenance timestamps must be timezone-aware")
