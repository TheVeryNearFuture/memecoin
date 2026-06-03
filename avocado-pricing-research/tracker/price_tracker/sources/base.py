"""BaseSource interface that all source adapters implement."""

from __future__ import annotations

import abc
import logging
from typing import List

import requests

from ..models import PriceRow

log = logging.getLogger(__name__)

DEFAULT_UA = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36 "
    "AvocadoPriceTracker/0.2 (+https://github.com/yourorg/avocado-price-tracker)"
)


class FetchError(RuntimeError):
    """Raised when a source can't be fetched (network, HTTP, parse error)."""


class BaseSource(abc.ABC):
    name: str = ""
    cadence: str = ""
    description: str = ""

    def __init__(self, session: requests.Session | None = None, timeout: int = 30):
        self.session = session or requests.Session()
        self.session.headers.setdefault("User-Agent", DEFAULT_UA)
        self.timeout = timeout

    @abc.abstractmethod
    def fetch(self) -> List[PriceRow]:
        raise NotImplementedError

    def parse_for_test(self, payload):  # pragma: no cover
        raise NotImplementedError(f"{self.name} has no test parser")

    def _get(self, url: str, **kw) -> requests.Response:
        log.info("GET %s", url)
        try:
            r = self.session.get(url, timeout=self.timeout, **kw)
        except requests.RequestException as e:
            raise FetchError(f"{self.name}: network error fetching {url}: {e}") from e
        if r.status_code >= 400:
            raise FetchError(f"{self.name}: HTTP {r.status_code} from {url}")
        return r
