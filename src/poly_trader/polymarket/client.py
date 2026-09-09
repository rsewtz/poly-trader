"""Bounded public Gamma GET requests. No authentication or trading endpoints."""

import json
import ssl
import time
from http.client import HTTPException
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from poly_trader.polymarket.errors import ProviderError


class GammaClient:
    def __init__(self, *, timeout: float = 15.0) -> None:
        if not 0 < timeout <= 60:
            raise ValueError("timeout must be between 0 and 60 seconds")
        self.timeout = timeout

    def get(self, path: str, params: dict[str, str | int]) -> Any:
        # Deliberate allowlist: no generic arbitrary-endpoint HTTP API.
        if path not in ("/events", "/tags/slug/nfl"):
            raise ValueError("Unsupported public discovery endpoint")
        url = "https://gamma-api.polymarket.com" + path
        if params:
            url += "?" + urlencode(params)
        request = Request(url, headers={"Accept": "application/json",
                                       "User-Agent": "poly-trader/0.1"}, method="GET")
        for attempt in range(3):
            try:
                with urlopen(request, timeout=self.timeout) as response:
                    body = response.read()
                return json.loads(body)
            except HTTPError as exc:
                code = exc.code
                exc.close()
                if code not in (429, 500, 502, 503, 504) or attempt == 2:
                    raise ProviderError(f"Gamma {path}: HTTP {code}") from exc
            except (URLError, OSError, HTTPException) as exc:
                reason = exc.reason if isinstance(exc, URLError) else exc
                if isinstance(reason, ssl.SSLCertVerificationError):
                    raise ProviderError(
                        f"Gamma {path}: TLS certificate verification failed; configure "
                        "Python's trusted CA bundle (SSL_CERT_FILE). Do not disable verification."
                    ) from exc
                if attempt == 2:
                    raise ProviderError(
                        f"Gamma {path}: network request failed after 3 attempts; "
                        "check connectivity and retry."
                    ) from exc
            except (ValueError, UnicodeError) as exc:
                raise ProviderError(f"Gamma {path}: response is not valid JSON") from exc
            time.sleep(0.5 * (2 ** attempt))
        raise AssertionError("unreachable")
