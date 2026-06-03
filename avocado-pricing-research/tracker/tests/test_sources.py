import json
import unittest
from datetime import date
from pathlib import Path

from price_tracker.models import Channel, Currency, Market, PriceUnit
from price_tracker.sources.avocados_aus import Source as AvAus
from price_tracker.sources.comtrade import Source as Comtrade
from price_tracker.sources.selina_wamucii import Source as Selina
from price_tracker.sources.singstat import Source as SingStat

FIX = Path(__file__).parent / "fixtures"


def _read(n): return (FIX / n).read_text(encoding="utf-8")


class TestSingStat(unittest.TestCase):
    def test_unit_value(self):
        rows = SingStat(resource_id="X").parse_for_test(json.loads(_read("singstat_sample.json")))
        self.assertEqual(len(rows), 3)
        au = next(r for r in rows if r.origin == "AU" and r.date == date(2025, 1, 1))
        self.assertAlmostEqual(au.price_low, 5.0, places=4)  # 150000/30000
        self.assertEqual(au.currency, Currency.SGD)


class TestComtrade(unittest.TestCase):
    def test_parse(self):
        rows = Comtrade(subscription_key="d").parse_for_test(json.loads(_read("comtrade_sample.json")))
        self.assertEqual(len(rows), 3)
        au = next(r for r in rows if r.origin == "AU" and r.date == date(2025, 1, 1))
        self.assertAlmostEqual(au.price_low, 3.7333, places=3)
        self.assertEqual(au.currency, Currency.USD)


class TestAvocadosAus(unittest.TestCase):
    def test_table(self):
        rows = AvAus().parse_for_test(_read("avocados_aus_sample.html"))
        self.assertGreaterEqual(len(rows), 8)
        self.assertTrue(all(r.channel == Channel.RETAIL for r in rows))
        self.assertEqual({"BNE", "SYD", "MEL", "PER"} & {r.city for r in rows},
                         {"BNE", "SYD", "MEL", "PER"})
        coles_bne = next(r for r in rows if r.city == "BNE" and "Coles" in (r.notes or ""))
        self.assertAlmostEqual(coles_bne.price_low, 1.50, places=2)


class TestSelina(unittest.TestCase):
    def test_ranges(self):
        rows = Selina().parse_for_test({
            Market.AU: _read("selina_au_sample.html"),
            Market.SG: _read("selina_sg_sample.html")})
        self.assertEqual(len(rows), 2)
        au = next(r for r in rows if r.market == Market.AU)
        sg = next(r for r in rows if r.market == Market.SG)
        self.assertAlmostEqual(au.price_low, 2.40, places=2)
        self.assertAlmostEqual(sg.price_high, 5.73, places=2)
        self.assertEqual(au.currency, Currency.USD)


if __name__ == "__main__":
    unittest.main()
