"""Currency conversion for netback comparison.

Default rates come from config.FXConfig (illustrative). `live_rates()` pulls
daily ECB reference rates from Frankfurter (https://www.frankfurter.app),
which is free and needs no key; on any failure it falls back to the configured
rates so the tool always runs.
"""

from __future__ import annotations

import logging
from typing import Optional

import requests

from .config import FXConfig
from .models import Currency

log = logging.getLogger(__name__)

FRANKFURTER_URL = "https://api.frankfurter.app/latest"
_SUPPORTED = ("AUD", "SGD", "USD")


def convert(amount: float, frm, to, fx: FXConfig) -> float:
    """Convert `amount` from currency `frm` to `to` using ->AUD rates."""
    f = frm.value if isinstance(frm, Currency) else str(frm)
    t = to.value if isinstance(to, Currency) else str(to)
    if f not in fx.to_aud or t not in fx.to_aud:
        raise KeyError(f"FX missing rate for {f} or {t}; have {sorted(fx.to_aud)}")
    amount_aud = amount * fx.to_aud[f]
    return amount_aud / fx.to_aud[t]


def live_rates(timeout: int = 15) -> Optional[FXConfig]:
    """Fetch daily AUD/SGD/USD reference rates. Returns None on failure."""
    try:
        # Base AUD; request SGD and USD per 1 AUD, then invert to ->AUD.
        r = requests.get(
            FRANKFURTER_URL, params={"from": "AUD", "to": "SGD,USD"}, timeout=timeout
        )
        r.raise_for_status()
        rates = r.json().get("rates", {})
        sgd_per_aud = float(rates["SGD"])
        usd_per_aud = float(rates["USD"])
        to_aud = {
            "AUD": 1.0,
            "SGD": 1.0 / sgd_per_aud,   # AUD per SGD
            "USD": 1.0 / usd_per_aud,   # AUD per USD
        }
        log.info("live FX: 1 AUD = %.4f SGD, %.4f USD", sgd_per_aud, usd_per_aud)
        return FXConfig(to_aud=to_aud, is_live=True,
                        note=f"Live ECB via Frankfurter ({r.json().get('date')})")
    except Exception as e:  # noqa: BLE001
        log.warning("live FX fetch failed (%s); using configured rates", e)
        return None
