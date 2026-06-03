# Avocado Pricing Research — Singapore & Australia (Hass)

## Purpose

For an Australian-based Hass avocado producer: identify the most reliable **live pricing sources** in the AU domestic market and the Singapore market, segmented by **grade** (Premium / Class 1 / Class 2) and **size** (tray count 16–30), and turn them into a tool that answers the two real questions:

- **Destination** — sell domestically or export to Singapore?
- **Timing** — when in the season is the export premium largest?

## What's inside

| Path | What it is |
|---|---|
| `sources/australia.md` | AU farmgate / wholesale / retail pricing sources, with access terms + reliability |
| `sources/singapore.md` | SG wholesale / CIF import / retail pricing sources |
| `sources/grading-standards.md` | Canonical `(grade, size_count)` mapping across Codex, UNECE, AU industry |
| `daily-sg-options.md` | Direct answer to "how much for daily SG pricing?" — four cost tiers |
| `sources-summary.csv` | Machine-readable inventory of every source |
| `next-steps.md` | Roadmap + data model + contacts to make |
| `tracker/` | **Runnable Python tool**: polls free sources, normalises currency, and computes the destination + timing decision |

## Quick answers (<5 minutes)

| Question | Go to |
|---|---|
| AU **wholesale** this week? | **ABARES Weekly Commodity Price Update** (free, Melbourne Markets) |
| AU **retail** this week? | **Avocados Australia Retail Pricing** (free, weekly Wed, BNE/SYD/MEL/PER) |
| AU **supply pressure** (price leading indicator)? | **Avocados Australia Infocado** (weekly volume + 4-wk forecast) |
| SG **CIF import by origin, last month**? | **SingStat** / **UN Comtrade**, HS **080440**, value ÷ volume per partner |
| SG **wholesale today**? | No free official feed — PPWC importer quotes / Tridge (paid) / retail scrape proxy |
| **Which destination & when**? | Run `tracker/` → `python -m price_tracker analyze` |

## Key findings

1. **AU side is well-covered for free** (ABARES + Avocados Australia + market agents).
2. **SG side has a structural gap at daily wholesale** — SFA publishes no price feed; true daily grade-resolved pricing comes from PPWC importer relationships or paid aggregators.
3. **SingStat HS 080440 monthly CIF is the best free anchor** for the AU→SG decision.
4. **Grade + size resolution matters** — the SingStat blended unit value (~USD 3.4/kg, 2023) hides a wide spread; Premium 20ct sits well above it, Class 2 30ct well below.
5. **The decision is a netback comparison, not a price comparison** — see `tracker/` and `next-steps.md`. After freight, export, and importer costs, the export premium is highly sensitive to FX and freight, so the tool makes every assumption explicit and editable.

## Scope caveats

- **Variety**: Hass only this pass. Shepard / Maluma / Reed noted for future.
- **Markets**: AU + SG only. HK / MY / TH / JP noted for future.
- **URL verification**: source pages were identified via web search; several landing pages return 403 to automated fetching, so spot-check URLs in a browser before relying on them operationally.
- **Cost & FX figures in the tracker are documented estimates**, not quotes — they are centralised in `tracker/price_tracker/config.py` and must be replaced with real numbers before acting on the output.
