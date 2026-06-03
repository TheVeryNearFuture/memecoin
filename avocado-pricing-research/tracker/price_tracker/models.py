"""Canonical data model for avocado price rows.

Mirrors the schema in ../next-steps.md §1 and the grade/size mapping in
../sources/grading-standards.md.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import date, datetime, timezone
from enum import Enum
from typing import Optional


class Market(str, Enum):
    AU = "AU"
    SG = "SG"


class Channel(str, Enum):
    FARMGATE = "FARMGATE"
    WHOLESALE = "WHOLESALE"
    CIF_IMPORT = "CIF_IMPORT"
    RETAIL = "RETAIL"
    B2B = "B2B"


class Grade(str, Enum):
    PREMIUM = "PREMIUM"
    CLASS_1 = "CLASS_1"
    CLASS_2 = "CLASS_2"
    UNGRADED = "UNGRADED"


class PriceUnit(str, Enum):
    PER_KG = "PER_KG"
    PER_CARTON = "PER_CARTON"
    PER_EACH = "PER_EACH"


class Currency(str, Enum):
    AUD = "AUD"
    SGD = "SGD"
    USD = "USD"


# Canonical AU tray-count sizes per 5.5 kg carton.
VALID_SIZE_COUNTS = {16, 18, 20, 22, 24, 26, 28, 30}

# Source label -> canonical Grade (see ../sources/grading-standards.md §4).
GRADE_LABEL_MAP = {
    "extra": Grade.PREMIUM,
    "premium": Grade.PREMIUM,
    "class i": Grade.CLASS_1,
    "class 1": Grade.CLASS_1,
    "class ii": Grade.CLASS_2,
    "class 2": Grade.CLASS_2,
}

# Approximate fruit mass per tray count (kg), for PER_EACH -> PER_KG conversion.
SIZE_COUNT_KG = {
    16: 0.340, 18: 0.300, 20: 0.275, 22: 0.250,
    24: 0.225, 26: 0.210, 28: 0.195, 30: 0.180,
}
DEFAULT_EACH_KG = 0.25      # ~20ct fruit when size unknown
DEFAULT_CARTON_KG = 5.5     # standard AU tray; ABARES cartons may be 10kg (see notes)


def map_grade_label(label: Optional[str]) -> Grade:
    if not label:
        return Grade.UNGRADED
    return GRADE_LABEL_MAP.get(label.strip().lower(), Grade.UNGRADED)


@dataclass
class PriceRow:
    """A single observed (or imputed) avocado price observation."""

    date: date                        # observation date (monthly aggregates: 1st of month)
    market: Market
    channel: Channel
    variety: str                      # "Hass" for this project
    price_low: float
    price_high: float
    price_unit: PriceUnit
    currency: Currency
    source: str                       # source_name from sources-summary.csv
    url: str
    grade: Grade = Grade.UNGRADED
    city: Optional[str] = None        # BNE/SYD/MEL/PER/SG
    origin: Optional[str] = None      # ISO country code; AU for domestic
    size_count: Optional[int] = None  # tray count per 5.5 kg carton
    pack: Optional[str] = None        # "5.5kg carton", "each", "bag_5"
    retrieved_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    notes: Optional[str] = None

    def __post_init__(self):
        if isinstance(self.market, str):
            self.market = Market(self.market)
        if isinstance(self.channel, str):
            self.channel = Channel(self.channel)
        if isinstance(self.grade, str):
            self.grade = Grade(self.grade)
        if isinstance(self.price_unit, str):
            self.price_unit = PriceUnit(self.price_unit)
        if isinstance(self.currency, str):
            self.currency = Currency(self.currency)
        if self.size_count is not None and self.size_count not in VALID_SIZE_COUNTS:
            existing = self.notes or ""
            self.notes = (existing + f" [non-standard size_count={self.size_count}]").strip()
        if self.price_low > self.price_high:
            raise ValueError(
                f"price_low ({self.price_low}) must be <= price_high ({self.price_high})"
            )

    @property
    def price_mid(self) -> float:
        return (self.price_low + self.price_high) / 2.0

    def to_csv_row(self) -> dict:
        d = asdict(self)
        d["date"] = self.date.isoformat()
        d["retrieved_at"] = self.retrieved_at.isoformat()
        return d


CSV_FIELDNAMES = [
    "date", "market", "city", "channel", "origin", "variety", "grade",
    "size_count", "pack", "price_low", "price_high", "price_unit", "currency",
    "source", "url", "retrieved_at", "notes",
]
