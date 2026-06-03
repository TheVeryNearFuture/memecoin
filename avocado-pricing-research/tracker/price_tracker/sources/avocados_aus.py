"""Avocados Australia — weekly retail price dashboard.

Page: https://avocado.org.au/our-programs/supply-chain-data/retail-pricing/
Scrapes the retailer x city table with the stdlib HTMLParser (no bs4).

NOTE: the live page often 403s automated requests and its table structure is
not guaranteed; the parser keys off a header row containing city names. Save a
real page into tests/fixtures and adjust if the structure changes.
"""

from __future__ import annotations

import logging
import re
from datetime import date
from html.parser import HTMLParser
from typing import List, Optional

from ..models import Channel, Currency, Market, PriceRow, PriceUnit
from .base import BaseSource

log = logging.getLogger(__name__)

PAGE_URL = "https://avocado.org.au/our-programs/supply-chain-data/retail-pricing/"
CITY_LOOKUP = {"brisbane":"BNE","sydney":"SYD","melbourne":"MEL","perth":"PER","adelaide":"ADL"}
PRICE_RE = re.compile(r"\$?\s*([0-9]+(?:\.[0-9]+)?)", re.IGNORECASE)


class _TableParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tables, self._t, self._r, self._chunks, self._in = [], None, None, None, False

    def handle_starttag(self, tag, attrs):
        if tag == "table": self._t = []
        elif tag == "tr" and self._t is not None: self._r = []
        elif tag in ("td", "th") and self._r is not None: self._chunks, self._in = [], True

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self._in:
            self._r.append(" ".join("".join(self._chunks).split())); self._in = False
        elif tag == "tr" and self._r is not None:
            self._t.append(self._r); self._r = None
        elif tag == "table" and self._t is not None:
            self.tables.append(self._t); self._t = None

    def handle_data(self, data):
        if self._in: self._chunks.append(data)


class Source(BaseSource):
    name = "avocados_aus"
    cadence = "weekly"
    description = ("Avocados Australia retail dashboard (Wed); "
                   "Coles/Woolworths/independents in BNE/SYD/MEL/PER.")

    def fetch(self) -> List[PriceRow]:
        return self.parse_for_test(self._get(PAGE_URL).text)

    def parse_for_test(self, html: str) -> List[PriceRow]:
        p = _TableParser(); p.feed(html)
        out: List[PriceRow] = []
        for table in p.tables:
            if len(table) < 2:
                continue
            header = [h.strip().lower() for h in table[0]]
            city_cols = {i: CITY_LOOKUP[h] for i, h in enumerate(header) if h in CITY_LOOKUP}
            if not city_cols:
                continue
            for row in table[1:]:
                if not row:
                    continue
                retailer = row[0].strip()
                if not retailer:
                    continue
                for i, city in city_cols.items():
                    if i >= len(row):
                        continue
                    pr = _price(row[i])
                    if pr is None:
                        continue
                    out.append(PriceRow(
                        date=date.today(), market=Market.AU, city=city,
                        channel=Channel.RETAIL, variety="Hass", pack="each",
                        price_low=pr, price_high=pr, price_unit=PriceUnit.PER_EACH,
                        currency=Currency.AUD, source=self.name, url=PAGE_URL,
                        notes=f"Retailer={retailer}",
                    ))
        if not out:
            log.warning("avocados_aus: no rows extracted")
        return out


def _price(cell: str) -> Optional[float]:
    if not cell:
        return None
    m = PRICE_RE.search(cell)
    try:
        return float(m.group(1)) if m else None
    except ValueError:
        return None
