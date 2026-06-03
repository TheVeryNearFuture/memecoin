import csv
import tempfile
import unittest
from datetime import date
from pathlib import Path

from price_tracker.models import Channel, Currency, Market, PriceRow, PriceUnit
from price_tracker.storage import append_rows, read_all


def _row(price_low=2.0, source="x", origin="AU"):
    return PriceRow(date=date(2025, 4, 1), market=Market.SG, channel=Channel.CIF_IMPORT,
                    variety="Hass", price_low=price_low, price_high=price_low + 0.5,
                    price_unit=PriceUnit.PER_KG, currency=Currency.SGD,
                    source=source, url="x", origin=origin)


class TestStorage(unittest.TestCase):
    def test_append_creates_header(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "log.csv"
            self.assertEqual(append_rows(p, [_row()]), 1)
            with p.open() as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(rows[0]["origin"], "AU")

    def test_dedup(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "log.csv"
            append_rows(p, [_row()])
            self.assertEqual(append_rows(p, [_row()]), 0)
            self.assertEqual(len(read_all(p)), 1)

    def test_distinct_kept(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "log.csv"
            append_rows(p, [_row(origin="AU")])
            self.assertEqual(append_rows(p, [_row(origin="PE")]), 1)
            self.assertEqual(len(read_all(p)), 2)


if __name__ == "__main__":
    unittest.main()
