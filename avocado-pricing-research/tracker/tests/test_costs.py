import unittest

from price_tracker.config import Config
from price_tracker.costs import (
    breakeven_sg_wholesale_sgd,
    compare_destinations,
    domestic_netback,
    export_netback,
)


class TestNetback(unittest.TestCase):
    def setUp(self):
        self.cfg = Config()  # default illustrative assumptions

    def test_domestic_netback(self):
        # 3.50 * 0.90 - 0.40 - 0.25 = 2.50
        nb = domestic_netback(3.50, self.cfg)
        self.assertAlmostEqual(nb.farmgate_netback_aud_per_kg, 2.50, places=3)
        self.assertEqual(nb.channel, "DOMESTIC")

    def test_export_netback(self):
        nb = export_netback(8.00, self.cfg)
        # worked example in reasoning: ~6.0093 AUD/kg
        self.assertAlmostEqual(nb.farmgate_netback_aud_per_kg, 6.0093, places=3)
        self.assertEqual(nb.channel, "EXPORT_SG")

    def test_compare_recommends_export_when_premium_positive(self):
        dec = compare_destinations(3.50, 8.00, self.cfg)
        self.assertEqual(dec.recommended, "EXPORT_SG")
        self.assertAlmostEqual(dec.premium_aud_per_kg, 6.0093 - 2.50, places=2)

    def test_air_freight_lowers_export_netback(self):
        self.cfg.costs.freight_mode = "air"
        nb = export_netback(8.00, self.cfg)
        # air freight 3.20 vs sea 0.40 => 2.80 lower
        self.assertAlmostEqual(nb.farmgate_netback_aud_per_kg, 6.0093 - 2.80, places=2)

    def test_breakeven_roundtrips(self):
        dom = domestic_netback(3.50, self.cfg).farmgate_netback_aud_per_kg
        be = breakeven_sg_wholesale_sgd(dom, self.cfg)
        # plugging breakeven SG price back into export should equal domestic netback
        exp = export_netback(be, self.cfg).farmgate_netback_aud_per_kg
        self.assertAlmostEqual(exp, dom, places=2)

    def test_low_sg_price_favours_domestic(self):
        dec = compare_destinations(3.50, 4.00, self.cfg)  # SG below breakeven (~4.23)
        self.assertEqual(dec.recommended, "DOMESTIC")


if __name__ == "__main__":
    unittest.main()
