"""ABARES Weekly Commodity Price Update — AU horticulture (Melbourne Wholesale Markets).

Page: https://www.agriculture.gov.au/abares/data/weekly-commodity-price-update/australian-horticulture-prices

Finds the latest .xlsx link on the page, downloads it, and extracts the avocado
row. Requires openpyxl (in requirements.txt). If openpyxl is missing it records
a MANUAL_REVIEW placeholder with the download URL rather than failing.

NOTE: the workbook layout is parsed heuristically (row whose first cell contains
"avocado"; min/max of the first numeric cells). Verify against a real file and
tighten the column indices before trusting the numbers.
"""

from __future__ import annotations

import logging
import re
from datetime import date
from typing import List
from urllib.parse import urljoin

from ..models import Channel, Currency, Market, PriceRow, PriceUnit
from .base import BaseSource, FetchError

log = logging.getLogger(__name__)

PAGE_URL = ("https://www.agriculture.gov.au/abares/data/"
            "weekly-commodity-price-update/australian-horticulture-prices")
XLSX_HREF_RE = re.compile(r'href="([^"]+\.xlsx)"', re.IGNORECASE)


class Source(BaseSource):
    name = "abares"
    cadence = "weekly"
    description = ("ABARES weekly horticulture prices at Melbourne Wholesale Markets; "
                   "downloads latest XLSX and extracts the avocado row.")

    def fetch(self) -> List[PriceRow]:
        page = self._get(PAGE_URL).text
        m = XLSX_HREF_RE.search(page)
        if not m:
            raise FetchError("abares: no .xlsx link found on landing page")
        xlsx_url = urljoin(PAGE_URL, m.group(1))
        try:
            import openpyxl  # noqa: F401
        except ImportError:
            log.warning("abares: openpyxl missing; recording placeholder. pip install openpyxl")
            return [PriceRow(
                date=date.today(), market=Market.AU, city="MEL", channel=Channel.WHOLESALE,
                variety="Hass", price_low=0.0, price_high=0.0,
                price_unit=PriceUnit.PER_CARTON, currency=Currency.AUD,
                source=self.name, url=xlsx_url,
                notes="MANUAL_REVIEW: openpyxl missing; download XLSX and ingest manually.",
            )]
        from io import BytesIO
        import openpyxl
        wb = openpyxl.load_workbook(BytesIO(self._get(xlsx_url).content), data_only=True)
        return self._parse_workbook(wb, xlsx_url)

    def parse_for_test(self, payload):
        return self._parse_workbook(payload, PAGE_URL)

    def _parse_workbook(self, wb, source_url: str) -> List[PriceRow]:
        out: List[PriceRow] = []
        for ws in wb.worksheets:
            for row in ws.iter_rows(values_only=True):
                if not row:
                    continue
                first = row[0].lower() if isinstance(row[0], str) else ""
                if "avocado" not in first:
                    continue
                nums = [c for c in row[1:] if isinstance(c, (int, float))]
                if len(nums) < 2:
                    continue
                out.append(PriceRow(
                    date=date.today(), market=Market.AU, city="MEL",
                    channel=Channel.WHOLESALE, variety="Hass",
                    price_low=float(min(nums[:4])), price_high=float(max(nums[:4])),
                    price_unit=PriceUnit.PER_CARTON, currency=Currency.AUD,
                    source=self.name, url=source_url, notes=f"Row label: {row[0]!r}",
                ))
        if not out:
            log.warning("abares: no avocado row found in workbook")
        return out
