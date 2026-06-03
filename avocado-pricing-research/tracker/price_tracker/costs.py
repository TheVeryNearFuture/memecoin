"""Landed-cost / netback model — the heart of the destination decision.

Both channels are reduced to a farmgate netback (AUD/kg) so they are directly
comparable. See ../next-steps.md §2 for the formula and ./config.py for the
assumptions (all editable, all estimates).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Tuple

from .config import Config
from .fx import convert
from .models import Currency


@dataclass
class NetbackBreakdown:
    channel: str                       # "DOMESTIC" | "EXPORT_SG"
    farmgate_netback_aud_per_kg: float
    lines: List[Tuple[str, float]] = field(default_factory=list)  # (label, AUD/kg signed)

    def render(self) -> str:
        out = [f"  {self.channel} netback waterfall (AUD/kg):"]
        for label, val in self.lines:
            sign = "+" if val >= 0 else "-"
            out.append(f"    {sign} {label:<34} {abs(val):>8.3f}")
        out.append(f"    = {'FARMGATE NETBACK':<34} {self.farmgate_netback_aud_per_kg:>8.3f}")
        return "\n".join(out)


def domestic_netback(au_wholesale_aud_per_kg: float, cfg: Config) -> NetbackBreakdown:
    c = cfg.costs
    gross = au_wholesale_aud_per_kg
    commission = -gross * c.au_agent_commission_pct
    packing = -c.au_packing_per_kg_aud
    freight = -c.au_freight_to_market_per_kg_aud
    net = gross + commission + packing + freight
    return NetbackBreakdown(
        channel="DOMESTIC",
        farmgate_netback_aud_per_kg=round(net, 4),
        lines=[
            ("AU wholesale price", gross),
            (f"agent commission ({c.au_agent_commission_pct:.0%})", commission),
            ("domestic packing", packing),
            ("freight to market", freight),
        ],
    )


def export_netback(sg_wholesale_sgd_per_kg: float, cfg: Config) -> NetbackBreakdown:
    """Work backward from the SG importer's wholesale SELL price to AU farmgate."""
    c = cfg.costs
    # Importer buys (landed basis) = sell / (1 + margin), less their local costs.
    importer_buy_sgd = sg_wholesale_sgd_per_kg / (1.0 + c.sg_importer_margin_pct)
    cif_sgd = importer_buy_sgd - c.sg_port_handling_per_kg_sgd - c.sg_cold_storage_per_kg_sgd
    cif_aud = convert(cif_sgd, Currency.SGD, Currency.AUD, cfg.fx)
    freight = -c.intl_freight_aud()
    fob_aud = cif_aud + freight
    exp_packing = -c.au_export_packing_per_kg_aud
    inland = -c.au_inland_to_port_per_kg_aud
    phyto = -c.au_phyto_cert_per_kg_aud
    net = fob_aud + exp_packing + inland + phyto

    margin_drop = convert(importer_buy_sgd - sg_wholesale_sgd_per_kg, Currency.SGD, Currency.AUD, cfg.fx)
    sg_local = convert(-(c.sg_port_handling_per_kg_sgd + c.sg_cold_storage_per_kg_sgd),
                       Currency.SGD, Currency.AUD, cfg.fx)
    return NetbackBreakdown(
        channel="EXPORT_SG",
        farmgate_netback_aud_per_kg=round(net, 4),
        lines=[
            ("SG wholesale price (AUD-equiv)",
             convert(sg_wholesale_sgd_per_kg, Currency.SGD, Currency.AUD, cfg.fx)),
            (f"importer margin ({c.sg_importer_margin_pct:.0%})", margin_drop),
            ("SG handling + cold storage", sg_local),
            (f"intl freight ({c.freight_mode})", freight),
            ("export packing", exp_packing),
            ("inland to port", inland),
            ("phyto cert", phyto),
        ],
    )


def breakeven_sg_wholesale_sgd(target_netback_aud: float, cfg: Config) -> float:
    """SG wholesale (SGD/kg) at which export netback equals `target_netback_aud`.

    Inverts export_netback():
      net = (cif_sgd * fx) - freight - exp_costs,  cif_sgd = sell/(1+m) - h - c
      => sell = (1+m) * ( (net + freight + exp_costs)/fx + h + c )
    """
    c = cfg.costs
    fx_sgd_to_aud = cfg.fx.to_aud["SGD"]
    exp_costs = (c.au_export_packing_per_kg_aud + c.au_inland_to_port_per_kg_aud
                 + c.au_phyto_cert_per_kg_aud)
    cif_sgd = (target_netback_aud + c.intl_freight_aud() + exp_costs) / fx_sgd_to_aud
    importer_buy_sgd = cif_sgd + c.sg_port_handling_per_kg_sgd + c.sg_cold_storage_per_kg_sgd
    return round(importer_buy_sgd * (1.0 + c.sg_importer_margin_pct), 4)


@dataclass
class DestinationDecision:
    domestic: NetbackBreakdown
    export: NetbackBreakdown
    recommended: str          # "DOMESTIC" | "EXPORT_SG"
    premium_aud_per_kg: float # export - domestic (positive => export wins)
    breakeven_sg_sgd_per_kg: float

    def render(self) -> str:
        lines = [
            self.domestic.render(),
            self.export.render(),
            "",
            f"  RECOMMENDED: {self.recommended}",
            f"  Export premium over domestic: AUD {self.premium_aud_per_kg:+.3f}/kg",
            f"  Breakeven SG wholesale (export == domestic): SGD "
            f"{self.breakeven_sg_sgd_per_kg:.3f}/kg",
        ]
        return "\n".join(lines)


def compare_destinations(au_wholesale_aud_per_kg: float,
                         sg_wholesale_sgd_per_kg: float,
                         cfg: Config) -> DestinationDecision:
    dom = domestic_netback(au_wholesale_aud_per_kg, cfg)
    exp = export_netback(sg_wholesale_sgd_per_kg, cfg)
    premium = round(exp.farmgate_netback_aud_per_kg - dom.farmgate_netback_aud_per_kg, 4)
    return DestinationDecision(
        domestic=dom,
        export=exp,
        recommended="EXPORT_SG" if premium > 0 else "DOMESTIC",
        premium_aud_per_kg=premium,
        breakeven_sg_sgd_per_kg=breakeven_sg_wholesale_sgd(dom.farmgate_netback_aud_per_kg, cfg),
    )
