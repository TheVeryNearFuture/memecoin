"""Central configuration: FX rates and the landed-cost / netback assumptions.

EVERY NUMBER HERE IS A DOCUMENTED ESTIMATE, not a quote. Replace with real
figures (freight forwarder, importer, market agent) before acting on output.
Override at runtime by passing a JSON file to `load_config()`.

Singapore note: fresh produce is duty-free (no tariff; zero under SAFTA).
9% GST is charged at import but is recoverable for GST-registered importers,
so it is a cashflow item, not a margin cost — excluded from the netback.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Dict, Optional


@dataclass
class FXConfig:
    """Rates expressed as 'units of AUD per 1 unit of currency' (i.e. ->AUD).

    Illustrative mid-2026 cross-consistent values:
      1 AUD ≈ 0.66 USD  ->  1 USD ≈ 1.515 AUD
      1 AUD ≈ 0.88 SGD  ->  1 SGD ≈ 1.136 AUD
    Replace with live rates (Frankfurter/ECB) via fx.live_rates().
    """

    to_aud: Dict[str, float] = field(
        default_factory=lambda: {"AUD": 1.0, "SGD": 1.136, "USD": 1.515}
    )
    is_live: bool = False
    note: str = "ILLUSTRATIVE mid-2026 rates — replace with live FX before acting."


@dataclass
class CostConfig:
    """Per-kg cost assumptions. All values are estimates to validate."""

    # --- Domestic channel (sell at an AU central market) ---
    au_agent_commission_pct: float = 0.10       # market agent commission on wholesale
    au_packing_per_kg_aud: float = 0.40         # domestic cartons/handling
    au_freight_to_market_per_kg_aud: float = 0.25

    # --- Export channel: AU-side costs to FOB ---
    au_export_packing_per_kg_aud: float = 0.55  # export cartons, CA liners
    au_inland_to_port_per_kg_aud: float = 0.18
    au_phyto_cert_per_kg_aud: float = 0.06      # phytosanitary cert + inspection

    # --- Export channel: freight AU -> SG ---
    freight_mode: str = "sea"                   # "sea" | "air"
    sea_freight_au_sg_per_kg_aud: float = 0.40  # reefer / controlled-atmosphere
    air_freight_au_sg_per_kg_aud: float = 3.20

    # --- Export channel: SG-side (deducted to back out CIF from wholesale) ---
    sg_importer_margin_pct: float = 0.22        # importer/distributor markup over landed
    sg_port_handling_per_kg_sgd: float = 0.12
    sg_cold_storage_per_kg_sgd: float = 0.10
    sg_import_duty_pct: float = 0.0             # Singapore fresh produce = duty free

    def intl_freight_aud(self) -> float:
        return (
            self.air_freight_au_sg_per_kg_aud
            if self.freight_mode == "air"
            else self.sea_freight_au_sg_per_kg_aud
        )


@dataclass
class Config:
    fx: FXConfig = field(default_factory=FXConfig)
    costs: CostConfig = field(default_factory=CostConfig)

    def to_json(self) -> str:
        return json.dumps({"fx": asdict(self.fx), "costs": asdict(self.costs)}, indent=2)


def load_config(path: Optional[str] = None) -> Config:
    """Load Config, overlaying any keys present in the given JSON file."""
    cfg = Config()
    if not path:
        return cfg
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if "fx" in data:
        for k, v in data["fx"].items():
            setattr(cfg.fx, k, v)
    if "costs" in data:
        for k, v in data["costs"].items():
            setattr(cfg.costs, k, v)
    return cfg
