import unittest

from price_tracker.config import FXConfig
from price_tracker.fx import convert
from price_tracker.models import Currency


class TestFX(unittest.TestCase):
    def setUp(self):
        self.fx = FXConfig()  # AUD:1.0, SGD:1.136, USD:1.515

    def test_identity(self):
        self.assertAlmostEqual(convert(100, Currency.AUD, Currency.AUD, self.fx), 100.0)

    def test_sgd_to_aud(self):
        self.assertAlmostEqual(convert(100, Currency.SGD, Currency.AUD, self.fx), 113.6, places=3)

    def test_usd_to_sgd_cross(self):
        # 100 USD -> AUD 151.5 -> SGD 151.5/1.136
        self.assertAlmostEqual(convert(100, Currency.USD, Currency.SGD, self.fx),
                               151.5 / 1.136, places=4)

    def test_missing_rate(self):
        with self.assertRaises(KeyError):
            convert(1, "EUR", Currency.AUD, self.fx)


if __name__ == "__main__":
    unittest.main()
