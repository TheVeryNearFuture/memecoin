"""Selina Wamucii — daily indicative price ranges for AU and SG.

AU: https://www.selinawamucii.com/insights/prices/australia/avocados/
SG: https://www.selinawamucii.com/insights/prices/singapore/avocados/
Reliability 2/5 — directional cross-check only. Pages often 403 bots.
"""

from __future__ import annotations

import logging
import re
from datetime import date
from typing import List, Optional

from ..models import Channel, Currency, Market, PriceRow, PriceUnit
from .base import BaseSource, FetchError

log = logging.getLogger(__name__)

URLS = {
    Market.AU: "https://www.selinawamucii.com/insights/prices/australia/avocados/",
    Market.SG: "https://www.selinawamucii.com/insights/prices/singapore/avocados/",
}
RANGE_RE = re.compile(
    r"between\s+US\$\s*([0-9]+(?:\.[0-9]+)?)\s+and\s+US\$\s*([0-9]+(?:\.[0-9]+)?)",
    re.IGNORECASE)
LOCAL_RE = re.compile(
    r"(?:A\$|AUD|S\$|SGD)\s*([0-9]+(?:\.[0-9]+)?)\s*(?:and|to|-)\s*"
    r"(?:A\$|AUD|S\$|SGD)?\s*([0-9]+(?:\.[0-9]+)?)", re.IGNORECASE)


class Source(BaseSource):
    name = "selina_wamucii"
    cadence = "daily"
    description = "Selina Wamucii indicative daily price ranges (AU + SG)."

    def fetch(self) -> List[PriceRow]:
        rows: List[PriceRow] = []
        for market, url in URLS.items():
            try:
                html = self._get(url).text
            except FetchError as e:
                log.warning("selina_wamucii: skip %s: %s", market.value, e)
                continue
            row = self._parse_one(html, market, url)
            if row:
                rows.append(row)
        return rows

    def parse_for_test(self, payload):
        out = []
        for market, html in payload.items():
            row = self._parse_one(html, market, URLS[market])
            if row:
                out.append(row)
        return out

    def _parse_one(self, html, market, url) -> Optional[PriceRow]:
        m = RANGE_RE.search(html)
        if m:
            lo, hi, cur = float(m.group(1)), float(m.group(2)), Currency.USD
        else:
            m2 = LOCAL_RE.search(html)
            if not m2:
                log.warning("selina_wamucii %s: no price range found", market.value)
                return None
            lo, hi = float(m2.group(1)), float(m2.group(2))
            cur = Currency.AUD if market == Market.AU else Currency.SGD
        return PriceRow(
            date=date.today(), market=market,
            city="SG" if market == Market.SG else None, channel=Channel.WHOLESALE,
            variety="Hass", price_low=min(lo, hi), price_high=max(lo, hi),
            price_unit=PriceUnit.PER_KG, currency=cur, source=self.name, url=url,
            notes="Indicative; opaque methodology; cross-check only (2/5).",
        )
