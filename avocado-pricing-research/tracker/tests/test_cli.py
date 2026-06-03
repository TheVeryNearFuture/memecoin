import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from price_tracker import cli


class TestCLI(unittest.TestCase):
    def test_list(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = cli.main(["list"])
        out = buf.getvalue()
        self.assertEqual(rc, 0)
        for name in ("singstat", "comtrade", "abares", "avocados_aus", "selina_wamucii"):
            self.assertIn(name, out)

    def test_analyze_manual_prices(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = cli.main(["analyze", "--au-wholesale", "3.5", "--sg-wholesale", "8.0"])
        out = buf.getvalue()
        self.assertEqual(rc, 0)
        self.assertIn("RECOMMENDED: EXPORT_SG", out)
        self.assertIn("Breakeven SG wholesale", out)

    def test_seed_then_analyze_then_show(self):
        with tempfile.TemporaryDirectory() as d:
            log = str(Path(d) / "log.csv")
            buf = io.StringIO()
            with redirect_stdout(buf):
                self.assertEqual(cli.main(["seed", "--log", log]), 0)
                self.assertEqual(cli.main(["analyze", "--log", log]), 0)
                self.assertEqual(cli.main(["show", "--log", log, "--tail", "5"]), 0)
            out = buf.getvalue()
            self.assertIn("ILLUSTRATIVE", out)
            self.assertIn("seasonality", out.lower())


if __name__ == "__main__":
    unittest.main()
