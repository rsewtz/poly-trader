"""Retrieve one public CSV release, with bounded requests and verified TLS."""

from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha256
from http.client import HTTPException
import ssl
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from poly_trader.data.provenance import DataProvenance

SOURCE_URL = "https://github.com/nflverse/nflverse-data/releases/download/schedules/games.csv"
SOURCE = "nflverse-schedules"
MAX_BYTES = 10 * 1024 * 1024


class NFLDataError(Exception):
    """Understandable ingestion, cache, or normalization failure."""


@dataclass(frozen=True)
class Capture:
    content: bytes
    provenance: DataProvenance


class NflverseClient:
    def fetch(self) -> Capture:
        request = Request(SOURCE_URL, headers={"User-Agent": "poly-trader/0.1",
                                              "Accept": "text/csv"}, method="GET")
        for attempt in range(3):
            try:
                with urlopen(request, timeout=20) as response:
                    content = response.read(MAX_BYTES + 1)
                if len(content) > MAX_BYTES:
                    raise NFLDataError("NFL schedules response exceeds the 10 MiB limit")
                return Capture(content, DataProvenance(
                    source=SOURCE, source_url=SOURCE_URL,
                    content_sha256=sha256(content).hexdigest(),
                    retrieved_at=datetime.now(timezone.utc),
                ))
            except HTTPError as exc:
                code = exc.code
                exc.close()
                if code not in (429, 500, 502, 503, 504) or attempt == 2:
                    raise NFLDataError(f"NFL schedules request failed: HTTP {code}") from exc
            except (URLError, OSError, HTTPException) as exc:
                reason = exc.reason if isinstance(exc, URLError) else exc
                if isinstance(reason, ssl.SSLCertVerificationError):
                    raise NFLDataError(
                        "NFL schedules TLS verification failed; configure a trusted "
                        "CA bundle with SSL_CERT_FILE. Do not disable verification."
                    ) from exc
                if attempt == 2:
                    raise NFLDataError("NFL schedules network request failed after 3 attempts") from exc
            time.sleep(0.5 * 2 ** attempt)
        raise AssertionError("unreachable")
