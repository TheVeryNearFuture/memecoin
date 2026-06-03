# Avocado price tracker + destination/timing analyzer

Runnable Python tool that (1) polls the **free** sources catalogued in `../sources/`,
(2) normalises currency, and (3) computes the **destination decision** (sell
domestic vs export to Singapore) and the **timing window** (which months carry the
biggest export premium). This is Phase 2 of the research project.

## Install
```bash
cd tracker
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

## Quickstart — see the decision in 20 seconds
```bash
# Load the ILLUSTRATIVE seed dataset (derived from documented research figures)
python -m price_tracker seed

# Compute destination + timing on it
python -m price_tracker analyze
```
The seed banner makes clear the numbers are illustrative, not live. Replace by
fetching real sources (below) before acting.

## Decide from manual prices (no log needed)
```bash
python -m price_tracker analyze --au-wholesale 3.50 --sg-wholesale 8.00
# prints both netback waterfalls, the recommendation, and the breakeven SG price
```

## Use live FX
```bash
python -m price_tracker analyze --live-fx        # daily ECB rates via Frankfurter
python -m price_tracker config --live-fx         # inspect effective FX + cost assumptions
```

## Fetch real prices
```bash
python -m price_tracker list                      # show sources
python -m price_tracker fetch --source abares     # AU wholesale (needs openpyxl)
python -m price_tracker fetch --all               # all sources -> data/price_log.csv
python -m price_tracker show --tail 20
```

| Source | Cadence | Config needed |
|---|---|---|
| `singstat` | monthly | `SINGSTAT_TRADE_TABLE_ID` (table id from tablebuilder.singstat.gov.sg) |
| `comtrade` | monthly | `COMTRADE_SUBSCRIPTION_KEY` (free key from comtradeplus.un.org) |
| `abares` | weekly | openpyxl (in requirements) |
| `avocados_aus` | weekly | none |
| `selina_wamucii` | daily | none |

Not implemented (relationship/paid/anti-bot): PPWC importer quotes, Tridge/Mintec,
FairPrice/RedMart scrape — the adapter structure is in place to add them.

## The decision model (`costs.py` + `config.py`)
Both channels reduce to a **farmgate netback (AUD/kg)**:
```
domestic = au_wholesale*(1-agent_commission) - packing - freight_to_market
export   = ((sg_wholesale/(1+importer_margin)) - sg_handling - sg_cold_storage)*FX(SGD->AUD)
           - intl_freight - export_packing - inland_to_port - phyto_cert
```
`analyze` prints the full waterfall, the recommendation, the export premium, and
the **breakeven SG wholesale price**. Singapore fresh-produce duty = 0 (SAFTA);
9% GST is recoverable, excluded.

> ⚠ **Every cost and FX number in `config.py` is a documented ESTIMATE.** Replace
> with real freight/importer/agent quotes before acting. Override at runtime:
> `python -m price_tracker analyze --config my_assumptions.json`

## Timing / seasonality
With a multi-month log (seed, or real SingStat/Comtrade history), `analyze` prints
the monthly export premium and ranks the best export window. In the seed shape the
window lands around the AU autumn glut (low domestic price) overlapping firm SG
import demand — illustrating the method.

## Schedule (cron)
```cron
0 12 * * *  cd /path/tracker && .venv/bin/python -m price_tracker fetch --source selina_wamucii
0 8  * * 4  cd /path/tracker && .venv/bin/python -m price_tracker fetch --source abares
0 9  * * 4  cd /path/tracker && .venv/bin/python -m price_tracker fetch --source avocados_aus
0 6  5 * *  cd /path/tracker && .venv/bin/python -m price_tracker fetch --source singstat
0 6  5 * *  cd /path/tracker && .venv/bin/python -m price_tracker fetch --source comtrade
```

## Tests
```bash
python -m unittest discover -s tests -v   # mocked HTTP; no network needed
```

## Caveats
- HTML/XLSX parsers (`avocados_aus`, `abares`, `singstat`) key off page/file
  structures not verified against live data in the build environment — save a
  fresh copy into `tests/fixtures/` and adjust if a source restructures.
- Some sources 403 automated requests; failures are isolated per-source and logged.
- `data/price_log.csv` is git-ignored and created on first `seed`/`fetch`.
