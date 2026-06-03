# Next Steps — From Sources to a Destination + Timing Decision

The `tracker/` tool now does three things: (1) pulls prices from free sources, (2) normalises currency, (3) computes a **netback comparison** and **seasonality** to answer destination + timing. This doc is the roadmap around it.

## 1. Data model (implemented in `tracker/price_tracker/models.py`)
```
date, market, city, channel, origin, variety, grade, size_count, pack,
price_low, price_high, price_unit, currency, source, url, retrieved_at, notes
```
Grade/size labels are normalised per `sources/grading-standards.md`.

## 2. The decision is a NETBACK comparison, not a price comparison
Implemented in `tracker/price_tracker/costs.py`:
```
domestic_netback = au_wholesale * (1 - agent_commission) - packing - freight_to_market
export_netback   = ( (sg_wholesale/(1+importer_margin)) - sg_handling - sg_cold_storage ) * FX(SGD->AUD)
                   - intl_freight - export_packing - inland_to_port - phyto_cert
recommendation   = max(domestic, export); premium = export - domestic
breakeven_sg     = SG wholesale price at which export_netback == domestic_netback
```
Every coefficient lives in `tracker/price_tracker/config.py` and is a **documented estimate to replace with real quotes**. Singapore fresh-produce duty = 0 (SAFTA / no tariff); 9% GST is recoverable, excluded.

## 3. Timing / seasonality (implemented in `tracker/price_tracker/analysis.py`)
- Build the monthly SG CIF series (SingStat/Comtrade, multi-year) and AU wholesale series.
- Compute the **monthly export premium** = export_netback − domestic_netback.
- Best export window = months where AU domestic is depressed (e.g. early-year WA Hass + Qld Shepard overlap glut) **and** SG demand is firm (Mar–Sep). The tool ranks months by premium.

## 4. Contacts to make (before trusting the output)
1. `data@avocado.org.au` — Infocado access + historical retail CSV.
2. SFA food-import desk — licensed PPWC avocado importer list.
3. Cold-email 3 PPWC importers (Vitafresh, SFI Foods, Ban Choon) — indicative weekly AU Hass Premium 18/20/22ct prices.
4. Your existing AU market agents — daily clearance prices by grade/tray.
5. A freight forwarder — real AU→SG sea-reefer (CA) and air rates per kg, to replace the cost estimates in `config.py`.

## 5. Later extensions
- Replace estimated freight/margins in `config.py` with quotes; wire live FX (Frankfurter) which is already supported.
- Add Shepard / Maluma varieties; add HK / MY / TH / JP destinations (each has a SingStat-equivalent trade-stats source).
- Persist a rolling 12-week series and chart the SG-vs-AU netback line.
- Add the PPWC importer-quote and SG retail-scrape adapters (structure is in place in `tracker/price_tracker/sources/`).
