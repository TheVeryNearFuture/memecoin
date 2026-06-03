"""Decision + timing analysis built on top of the price log and cost model.

- normalise any PriceRow to AUD/kg
- pull a representative price per (market, channel)
- compute monthly seasonality and rank export-favourable months
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from statistics import mean
from typing import Dict, List, Optional

from .config import Config
from .costs import DestinationDecision, compare_destinations
from .fx import convert
from .models import (
    Channel,
    Currency,
    Market,
    PriceRow,
    PriceUnit,
    SIZE_COUNT_KG,
    DEFAULT_EACH_KG,
    DEFAULT_CARTON_KG,
)

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
          "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def to_aud_per_kg(row: PriceRow, cfg: Config) -> float:
    """Normalise a row's mid price to AUD per kg."""
    price = convert(row.price_mid, row.currency, Currency.AUD, cfg.fx)
    if row.price_unit == PriceUnit.PER_KG:
        return price
    if row.price_unit == PriceUnit.PER_EACH:
        kg = SIZE_COUNT_KG.get(row.size_count or 0, DEFAULT_EACH_KG)
        return price / kg
    if row.price_unit == PriceUnit.PER_CARTON:
        kg = DEFAULT_CARTON_KG
        if row.pack and "10" in row.pack:
            kg = 10.0
        return price / kg
    raise ValueError(f"unknown price_unit {row.price_unit}")


def representative_price(rows: List[PriceRow], market: Market, channel: Channel,
                         cfg: Config, currency: Optional[Currency] = None) -> Optional[float]:
    """Most recent matching row's price; AUD/kg unless `currency` given (native/kg)."""
    matches = [r for r in rows if r.market == market and r.channel == channel]
    if not matches:
        return None
    latest = max(matches, key=lambda r: r.date)
    if currency is None:
        return to_aud_per_kg(latest, cfg)
    # Return native per-kg in requested currency (assumes per-kg rows).
    return convert(latest.price_mid, latest.currency, currency, cfg.fx)


@dataclass
class MonthlyPremium:
    month: int
    au_wholesale_aud: float
    sg_wholesale_sgd: float
    export_premium_aud_per_kg: float


def seasonality(rows: List[PriceRow], cfg: Config) -> List[MonthlyPremium]:
    """For each calendar month with data, compute the export premium (AUD/kg)."""
    au = _monthly_mean(rows, Market.AU, Channel.WHOLESALE, Currency.AUD, cfg)
    sg = _monthly_mean(rows, Market.SG, Channel.WHOLESALE, Currency.SGD, cfg)
    out: List[MonthlyPremium] = []
    for m in range(1, 13):
        if m not in au or m not in sg:
            continue
        dec = compare_destinations(au[m], sg[m], cfg)
        out.append(MonthlyPremium(
            month=m,
            au_wholesale_aud=round(au[m], 3),
            sg_wholesale_sgd=round(sg[m], 3),
            export_premium_aud_per_kg=dec.premium_aud_per_kg,
        ))
    return out


def _monthly_mean(rows: List[PriceRow], market: Market, channel: Channel,
                  currency: Currency, cfg: Config) -> Dict[int, float]:
    buckets: Dict[int, List[float]] = {}
    for r in rows:
        if r.market != market or r.channel != channel:
            continue
        buckets.setdefault(r.date.month, []).append(
            convert(r.price_mid, r.currency, currency, cfg.fx)
        )
    return {m: mean(v) for m, v in buckets.items()}


def best_export_window(season: List[MonthlyPremium], top_n: int = 3) -> List[MonthlyPremium]:
    return sorted(season, key=lambda p: p.export_premium_aud_per_kg, reverse=True)[:top_n]


def render_seasonality(season: List[MonthlyPremium]) -> str:
    if not season:
        return "  (no monthly AU+SG wholesale data to compute seasonality)"
    lines = [f"  {'Month':<5} {'AU whl AUD/kg':>14} {'SG whl SGD/kg':>14} {'Export premium AUD/kg':>22}"]
    for p in season:
        lines.append(
            f"  {MONTHS[p.month-1]:<5} {p.au_wholesale_aud:>14.2f} "
            f"{p.sg_wholesale_sgd:>14.2f} {p.export_premium_aud_per_kg:>22.3f}"
        )
    best = best_export_window(season)
    names = ", ".join(MONTHS[p.month-1] for p in best)
    lines.append(f"\n  Best export window (highest premium): {names}")
    return "\n".join(lines)


@dataclass
class AnalysisResult:
    decision: Optional[DestinationDecision]
    season: List[MonthlyPremium]
    au_wholesale_aud: Optional[float]
    sg_wholesale_sgd: Optional[float]
    on_seed_data: bool

    def render(self) -> str:
        parts = []
        if self.on_seed_data:
            parts.append(
                "  ⚠ Running on ILLUSTRATIVE seed data (source=seed_illustrative).\n"
                "    Numbers demonstrate the method; they are NOT live prices.\n"
            )
        if self.decision is None:
            parts.append("  Not enough current-price data for a destination decision.")
        else:
            parts.append(
                f"  Current representative prices: AU wholesale AUD "
                f"{self.au_wholesale_aud:.2f}/kg | SG wholesale SGD "
                f"{self.sg_wholesale_sgd:.2f}/kg\n"
            )
            parts.append(self.decision.render())
        parts.append("\n  --- Timing / seasonality ---")
        parts.append(render_seasonality(self.season))
        return "\n".join(parts)


def analyze(rows: List[PriceRow], cfg: Config) -> AnalysisResult:
    on_seed = bool(rows) and all(r.source == "seed_illustrative" for r in rows)
    au = representative_price(rows, Market.AU, Channel.WHOLESALE, cfg, currency=Currency.AUD)
    sg = representative_price(rows, Market.SG, Channel.WHOLESALE, cfg, currency=Currency.SGD)
    decision = compare_destinations(au, sg, cfg) if (au is not None and sg is not None) else None
    return AnalysisResult(
        decision=decision,
        season=seasonality(rows, cfg),
        au_wholesale_aud=au,
        sg_wholesale_sgd=sg,
        on_seed_data=on_seed,
    )
