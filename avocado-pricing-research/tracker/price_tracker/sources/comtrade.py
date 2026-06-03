"""UN Comtrade — Singapore (reporter 702) monthly imports under HS 080440.

Free tier needs a subscription key (Ocp-Apim-Subscription-Key). Get one free at
https://comtradeplus.un.org/. Set via constructor or env COMTRADE_SUBSCRIPTION_KEY.
"""

from __future__ import annotations

import logging
import os
from datetime import date, timedelta
from typing import List

from ..models import Channel, Currency, Market, PriceRow, PriceUnit
from .base import BaseSource, FetchError

log = logging.getLogger(__name__)

API_URL = "https://comtradeapi.un.org/data/v1/get/C/M/HS"
REPORTER_SG = "702"
HS_CODE = "080440"


class Source(BaseSource):
    name = "comtrade"
    cadence = "monthly"
    description = "UN Comtrade HS 080440 monthly imports into Singapore (mirror of SingStat)."

    def __init__(self, subscription_key: str | None = None, lookback_months: int = 12, **kw):
        super().__init__(**kw)
        self.subscription_key = subscription_key or os.environ.get("COMTRADE_SUBSCRIPTION_KEY", "")
        self.lookback_months = lookback_months

    def fetch(self) -> List[PriceRow]:
        if not self.subscription_key:
            raise FetchError(
                "comtrade: no subscription key. Free key at "
                "https://comtradeplus.un.org/; set COMTRADE_SUBSCRIPTION_KEY."
            )
        cur = date.today().replace(day=1) - timedelta(days=1)
        periods = []
        for _ in range(self.lookback_months):
            periods.append(f"{cur.year:04d}{cur.month:02d}")
            cur = cur.replace(day=1) - timedelta(days=1)
        params = {"reporterCode": REPORTER_SG, "period": ",".join(periods),
                  "partnerCode": "all", "cmdCode": HS_CODE, "flowCode": "M"}
        r = self._get(API_URL, params=params,
                      headers={"Ocp-Apim-Subscription-Key": self.subscription_key})
        try:
            payload = r.json()
        except ValueError as e:
            raise FetchError(f"comtrade: non-JSON response: {e}") from e
        return self.parse_for_test(payload)

    def parse_for_test(self, payload: dict) -> List[PriceRow]:
        out: List[PriceRow] = []
        for rec in payload.get("data") or []:
            val = _f(rec.get("primaryValue"))
            wt = _f(rec.get("netWgt") or rec.get("NetWeight"))
            period = str(rec.get("period") or "")
            iso = (rec.get("partnerISO") or "").upper()
            name = rec.get("partnerDesc") or iso
            if not val or not wt or len(period) != 6:
                continue
            try:
                d = date(int(period[:4]), int(period[4:6]), 1)
            except ValueError:
                continue
            out.append(PriceRow(
                date=d, market=Market.SG, city="SG", channel=Channel.CIF_IMPORT,
                origin=iso[:2] if len(iso) >= 2 else None, variety="Hass",
                price_low=round(val / wt, 4), price_high=round(val / wt, 4),
                price_unit=PriceUnit.PER_KG, currency=Currency.USD,
                source=self.name, url=API_URL,
                notes=f"HS 080440; blended across grades; partner={name}",
            ))
        return out


def _f(s) -> float:
    try:
        return float(str(s).replace(",", "").strip()) if s is not None else 0.0
    except ValueError:
        return 0.0
