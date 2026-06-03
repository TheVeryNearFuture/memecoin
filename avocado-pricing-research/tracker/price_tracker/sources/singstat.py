"""SingStat Table Builder — Singapore monthly imports under HS 080440 (avocados).

Computes per-origin CIF unit value (SGD/kg) = trade value / net weight.
API doc: https://tablebuilder.singstat.gov.sg/api-doc

Set the resource ID via constructor `resource_id` or env SINGSTAT_TRADE_TABLE_ID.
Look it up at https://tablebuilder.singstat.gov.sg/ (Merchandise Trade by
Commodity and Country, HS 8-digit). NOTE: the JSON-shape parser below is
written to SingStat's documented value/weight row layout but has not been run
against the live table in this environment — verify against a saved sample.
"""

from __future__ import annotations

import logging
import os
from datetime import date
from typing import List

from ..models import Channel, Currency, Market, PriceRow, PriceUnit
from .base import BaseSource, FetchError

log = logging.getLogger(__name__)

API_BASE = "https://tablebuilder.singstat.gov.sg/api/table/tabledata"


class Source(BaseSource):
    name = "singstat"
    cadence = "monthly"
    description = ("SingStat HS 080440 monthly imports into Singapore by partner; "
                   "derives CIF SGD/kg per origin lane.")

    def __init__(self, resource_id: str | None = None, **kw):
        super().__init__(**kw)
        self.resource_id = resource_id or os.environ.get("SINGSTAT_TRADE_TABLE_ID", "")

    def fetch(self) -> List[PriceRow]:
        if not self.resource_id:
            raise FetchError(
                "singstat: no resource_id. Set SINGSTAT_TRADE_TABLE_ID or pass "
                "resource_id from https://tablebuilder.singstat.gov.sg/"
            )
        r = self._get(f"{API_BASE}/{self.resource_id}", params={"seriesNoORrowNo": "all"})
        try:
            payload = r.json()
        except ValueError as e:
            raise FetchError(f"singstat: non-JSON response: {e}") from e
        return self.parse_for_test(payload)

    def parse_for_test(self, payload: dict) -> List[PriceRow]:
        url = f"{API_BASE}/{self.resource_id}"
        rows = (payload.get("Data") or {}).get("row") or []
        by_country: dict = {}
        for r in rows:
            label = (r.get("rowText") or "").strip()
            unit, base = "value", label
            for tag, kind in (("(kg)", "weight"), ("(SGD)", "value")):
                if label.lower().endswith(tag.lower()):
                    base, unit = label[: -len(tag)].strip(), kind
                    break
            by_country.setdefault(base, {})[unit] = r.get("columns") or []

        out: List[PriceRow] = []
        for country, parts in by_country.items():
            value_cols, weight_cols = parts.get("value") or [], parts.get("weight") or []
            if not value_cols or not weight_cols:
                continue
            weights = {c.get("key"): _f(c.get("value")) for c in weight_cols}
            for vc in value_cols:
                period, val = vc.get("key"), _f(vc.get("value"))
                wt = weights.get(period)
                d = _period_to_date(period)
                if not val or not wt or d is None:
                    continue
                out.append(PriceRow(
                    date=d, market=Market.SG, city="SG", channel=Channel.CIF_IMPORT,
                    origin=_iso(country), variety="Hass",
                    price_low=round(val / wt, 4), price_high=round(val / wt, 4),
                    price_unit=PriceUnit.PER_KG, currency=Currency.SGD,
                    source=self.name, url=url,
                    notes=f"HS 08044000; blended across grades; partner={country}",
                ))
        return out


def _f(s) -> float:
    try:
        return float(str(s).replace(",", "").strip()) if s is not None else 0.0
    except ValueError:
        return 0.0


def _period_to_date(period):
    if not period:
        return None
    months = {"jan":1,"feb":2,"mar":3,"apr":4,"may":5,"jun":6,
              "jul":7,"aug":8,"sep":9,"oct":10,"nov":11,"dec":12}
    parts = period.strip().replace("-", " ").split()
    try:
        if len(parts) == 2 and parts[1].lower()[:3] in months:
            return date(int(parts[0]), months[parts[1].lower()[:3]], 1)
        if len(parts) == 1:
            return date(int(parts[0]), 1, 1)
    except ValueError:
        return None
    return None


_ISO = {"Australia":"AU","Peru":"PE","Mexico":"MX","New Zealand":"NZ","Chile":"CL",
        "Kenya":"KE","Colombia":"CO","South Africa":"ZA","United States":"US",
        "Spain":"ES","Israel":"IL"}


def _iso(name): return _ISO.get(name, name)
