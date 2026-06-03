"""ILLUSTRATIVE seed dataset so `analyze` runs without live access.

Every row is labelled source='seed_illustrative' and carries provenance in
notes. Figures are derived from the documented research (see ../sources/*.md):
  - SingStat 2023 avg avocado import unit value ≈ USD 3,392/t = USD 3.39/kg (blended).
  - Reported SG import-equivalent retail SGD 5–6/kg; AU wholesale range; "$40/10kg carton".
  - Seasonal shape: AU domestic glut early-year (WA Hass + Qld Shepard overlap)
    depresses AU wholesale ~Feb–May; SG demand firm Mar–Sep.

These are NOT live prices. Replace by fetching real sources before acting.
"""

from __future__ import annotations

from datetime import date
from typing import List

from .models import Channel, Currency, Grade, Market, PriceRow, PriceUnit

YEAR = 2025
PROV = "ILLUSTRATIVE seed — derived from documented research figures, not live."

# Monthly AU wholesale (AUD/kg) — early-year glut low, spring tighter.
_AU_WHOLESALE = {
    1: (2.9, 3.6), 2: (2.4, 3.1), 3: (2.3, 3.0), 4: (2.4, 3.1),
    5: (2.7, 3.4), 6: (3.1, 3.9), 7: (3.4, 4.2), 8: (3.8, 4.6),
    9: (3.9, 4.7), 10: (3.6, 4.4), 11: (3.2, 4.0), 12: (3.0, 3.7),
}
# Monthly SG wholesale (SGD/kg) for AU-quality Hass — firm in import peak.
_SG_WHOLESALE = {
    1: (6.5, 7.5), 2: (6.6, 7.6), 3: (7.0, 8.2), 4: (7.4, 8.6),
    5: (7.6, 8.8), 6: (7.8, 9.0), 7: (7.8, 9.0), 8: (7.6, 8.8),
    9: (7.2, 8.4), 10: (6.8, 7.9), 11: (6.5, 7.5), 12: (6.4, 7.4),
}
# Monthly SG CIF blended unit value (USD/kg), anchored on ~3.39 (2023 avg).
_SG_CIF_USD = {
    1: 3.2, 2: 3.3, 3: 3.5, 4: 3.6, 5: 3.7, 6: 3.8,
    7: 3.8, 8: 3.6, 9: 3.4, 10: 3.2, 11: 3.1, 12: 3.1,
}


def seed_rows() -> List[PriceRow]:
    rows: List[PriceRow] = []
    for m in range(1, 13):
        lo, hi = _AU_WHOLESALE[m]
        rows.append(PriceRow(
            date=date(YEAR, m, 1), market=Market.AU, city="MEL",
            channel=Channel.WHOLESALE, variety="Hass", grade=Grade.CLASS_1,
            size_count=20, pack="5.5kg carton", price_low=lo, price_high=hi,
            price_unit=PriceUnit.PER_KG, currency=Currency.AUD,
            source="seed_illustrative", url="seed", notes=PROV,
        ))
        lo, hi = _SG_WHOLESALE[m]
        rows.append(PriceRow(
            date=date(YEAR, m, 1), market=Market.SG, city="SG",
            channel=Channel.WHOLESALE, variety="Hass", grade=Grade.PREMIUM,
            size_count=20, pack="4kg carton", price_low=lo, price_high=hi,
            price_unit=PriceUnit.PER_KG, currency=Currency.SGD,
            source="seed_illustrative", url="seed", notes=PROV,
        ))
        cif = _SG_CIF_USD[m]
        rows.append(PriceRow(
            date=date(YEAR, m, 1), market=Market.SG, city="SG",
            channel=Channel.CIF_IMPORT, variety="Hass", grade=Grade.UNGRADED,
            origin="AU", price_low=cif, price_high=cif,
            price_unit=PriceUnit.PER_KG, currency=Currency.USD,
            source="seed_illustrative", url="seed",
            notes=PROV + " HS 080440 blended unit value.",
        ))
    return rows
