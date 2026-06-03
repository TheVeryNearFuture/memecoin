import unittest
from datetime import date

from price_tracker.analysis import analyze, seasonality, to_aud_per_kg, best_export_window
from price_tracker.config import Config
from price_tracker.models import (
    Channel, Currency, Market, PriceRow, PriceUnit,
)
from price_tracker.seed_data import seed_rows


class TestNormalisation(unittest.TestCase):
    def setUp(self):
        self.cfg = Config()

    def test_per_each_to_per_kg(self):
        r = PriceRow(date=date(2025, 4, 1), market=Market.AU, channel=Channel.RETAIL,
                     variety="Hass", price_low=1.50, price_high=1.50,
                     price_unit=PriceUnit.PER_EACH, currency=Currency.AUD,
                     source="x", url="x", size_count=20, pack="each")
        # 1.50 / 0.275 kg ≈ 5.4545
        self.assertAlmostEqual(to_aud_per_kg(r, self.cfg), 1.50 / 0.275, places=3)

    def test_per_carton_10kg(self):
        r = PriceRow(date=date(2025, 4, 1), market=Market.AU, channel=Channel.WHOLESALE,
                     variety="Hass", price_low=40, price_high=40,
                     price_unit=PriceUnit.PER_CARTON, currency=Currency.AUD,
                     source="x", url="x", pack="10kg carton")
        self.assertAlmostEqual(to_aud_per_kg(r, self.cfg), 4.0, places=3)

    def test_sgd_per_kg_normalised(self):
        r = PriceRow(date=date(2025, 4, 1), market=Market.SG, channel=Channel.WHOLESALE,
                     variety="Hass", price_low=8.0, price_high=8.0,
                     price_unit=PriceUnit.PER_KG, currency=Currency.SGD,
                     source="x", url="x")
        self.assertAlmostEqual(to_aud_per_kg(r, self.cfg), 8.0 * 1.136, places=3)


class TestSeedAnalysis(unittest.TestCase):
    def setUp(self):
        self.cfg = Config()
        self.rows = seed_rows()

    def test_seed_shape(self):
        self.assertEqual(len(self.rows), 36)  # 12 months x 3 series

    def test_analyze_runs_on_seed(self):
        res = analyze(self.rows, self.cfg)
        self.assertTrue(res.on_seed_data)
        self.assertIsNotNone(res.decision)
        self.assertEqual(len(res.season), 12)

    def test_seasonality_identifies_export_window(self):
        season = seasonality(self.rows, self.cfg)
        best = best_export_window(season, top_n=3)
        best_months = {p.month for p in best}
        # April should be the (or near) top export-premium month in the seed shape
        self.assertIn(4, best_months)
        # Premium should be higher in April than January
        prem = {p.month: p.export_premium_aud_per_kg for p in season}
        self.assertGreater(prem[4], prem[1])


if __name__ == "__main__":
    unittest.main()
