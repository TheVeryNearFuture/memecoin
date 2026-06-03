import unittest
from datetime import date

from price_tracker.models import (
    Channel, Currency, Grade, Market, PriceRow, PriceUnit, map_grade_label,
)


class TestPriceRow(unittest.TestCase):
    def test_basic_construction(self):
        r = PriceRow(date=date(2025, 4, 1), market="SG", channel="CIF_IMPORT",
                     variety="Hass", price_low=3.10, price_high=3.60,
                     price_unit="PER_KG", currency="SGD", source="singstat",
                     url="x", origin="AU", grade="UNGRADED")
        self.assertEqual(r.market, Market.SG)
        self.assertEqual(r.channel, Channel.CIF_IMPORT)
        self.assertEqual(r.grade, Grade.UNGRADED)
        self.assertAlmostEqual(r.price_mid, 3.35)

    def test_price_low_high_validation(self):
        with self.assertRaises(ValueError):
            PriceRow(date=date(2025, 4, 1), market=Market.AU, channel=Channel.WHOLESALE,
                     variety="Hass", price_low=10, price_high=5,
                     price_unit=PriceUnit.PER_CARTON, currency=Currency.AUD,
                     source="abares", url="x")

    def test_non_standard_size_recorded(self):
        r = PriceRow(date=date(2025, 4, 1), market=Market.AU, channel=Channel.WHOLESALE,
                     variety="Hass", price_low=30, price_high=40,
                     price_unit=PriceUnit.PER_CARTON, currency=Currency.AUD,
                     source="abares", url="x", size_count=14)
        self.assertIn("non-standard size_count=14", r.notes)

    def test_to_csv_row_serialises(self):
        r = PriceRow(date=date(2025, 4, 1), market=Market.AU, channel=Channel.WHOLESALE,
                     variety="Hass", price_low=30, price_high=40,
                     price_unit=PriceUnit.PER_CARTON, currency=Currency.AUD,
                     source="abares", url="x")
        d = r.to_csv_row()
        self.assertEqual(d["date"], "2025-04-01")
        self.assertEqual(d["market"], "AU")
        self.assertIsInstance(d["retrieved_at"], str)


class TestGradeMapping(unittest.TestCase):
    def test_known(self):
        self.assertEqual(map_grade_label("Premium"), Grade.PREMIUM)
        self.assertEqual(map_grade_label("class i"), Grade.CLASS_1)
        self.assertEqual(map_grade_label("Class 2"), Grade.CLASS_2)
        self.assertEqual(map_grade_label("Extra"), Grade.PREMIUM)

    def test_unknown(self):
        self.assertEqual(map_grade_label(None), Grade.UNGRADED)
        self.assertEqual(map_grade_label("Big Boy"), Grade.UNGRADED)


if __name__ == "__main__":
    unittest.main()
