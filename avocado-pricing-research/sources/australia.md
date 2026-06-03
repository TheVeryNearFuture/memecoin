# Australia — Domestic Hass Avocado Pricing Sources

Scope: farmgate, wholesale (central markets), retail (supermarkets). Variety: **Hass**.
Grades in AU commercial practice: **Premium / Class 1 / Class 2**. Size: **tray count per 5.5 kg carton (16–30)**; premium pack-out is 18–23.

Reliability rating 1–5 (5 = industry-official with grade+size granularity, 1 = indicative only).

---

## 1. Avocados Australia — Retail Pricing Dashboard
- **URL**: https://avocado.org.au/our-programs/supply-chain-data/retail-pricing/
- **Data**: Weekly retail $ from Coles & Woolworths in BNE/SYD/MEL/PER, plus independents when online.
- **Grade/size**: Variety + coarse size; not full Premium/Class detail.
- **Frequency**: Weekly, **published Wednesdays**. **Lag**: ~1 day. **Access**: Free.
- **Reliability**: 4/5. **Retrieval**: scrape HTML table; historical via `data@avocado.org.au`.

## 2. Avocados Australia — Infocado
- **URL**: https://avocado.org.au/our-programs/supply-chain-data/infocado/
- **Data**: Weekly dispatched **volumes** by variety/pack/size + 4-week regional forecast (Hort Innovation AV22016).
- **Grade/size**: Full variety + pack + fruit size — best supply-side signal.
- **Frequency**: Weekly + quarterly. **Access**: Contributor/subscriber (levy-funded); email `data@avocado.org.au`.
- **Reliability**: 5/5 for volume; no direct price — combine with ABARES/Tridge to triangulate price.

## 3. ABARES Weekly Commodity Price Update (DAFF)
- **URL**: https://www.agriculture.gov.au/abares/data/weekly-commodity-price-update/australian-horticulture-prices
- **Data**: Movements in selected fruit/veg prices at **Melbourne Wholesale Markets**; avocado usually included.
- **Frequency**: Weekly. **Access**: Free, government. **Reliability**: 5/5.
- **Retrieval**: weekly XLSX on the page. **Primary free source for AU wholesale.**

## 4. Hort Innovation — Avocado Projects (AV22016 / AV20000)
- **URL**: https://www.horticulture.com.au/growers/help-your-business-grow/research-reports-publications-fact-sheets-and-more/av20000/
- **Data**: Levy-funded supply & trade data capture; published reports. **Access**: Free PDFs. **Reliability**: 5/5.

## 5. Central Produce Markets — Brisbane / Sydney / Melbourne
- **URLs**: https://brisbanemarkets.com.au · https://www.sydneymarkets.com.au · https://www.melbournemarkets.com.au
- **Data**: Physical wholesale hubs where daily price discovery happens. Daily grade-level prices require an **agent/broker relationship**.
- **Reliability**: 5/5 on daily via agent. **Use**: ground-truth daily wholesale.

## 6. Tridge — Australia Fresh Avocado
- **URLs**: https://www.tridge.com/intelligences/avocado/AU/price · https://dir.tridge.com/prices/fresh-avocado
- **Data**: Daily aggregated wholesale + farmgate. **Access**: teaser free; full/API paid (~USD 3k–15k/yr/seat per public reviews). **Reliability**: 3–4/5.

## 7. Foodbomb (B2B wholesale e-tailer)
- **URL**: https://www.foodbomb.com.au/wholesale-products/hass-avocados
- **Data**: Live B2B list prices per carton (HoReCa spot). **Access**: free browse, account for prices. **Reliability**: 3/5.

## 8. Selina Wamucii — Australia Avocado Prices
- **URL**: https://www.selinawamucii.com/insights/prices/australia/avocados/
- **Data**: Daily indicative national range. **Access**: Free. **Reliability**: 2/5 — directional cross-check only.

## 9. IndexBox — Australia Avocado Market Report
- **URL**: https://www.indexbox.io/store/australia-avocados-market-report-analysis-and-forecast-to-2025/
- **Data**: Aggregated report incl. historical price series. **Access**: paid per report (~USD 1–3k). **Reliability**: 3/5.

---

## Recommended free + low-cost starting kit
1. **ABARES** weekly (free wholesale). 2. **Avocados Australia retail** (free weekly). 3. **Infocado** (volume leading indicator). 4. **≥1 broker** at a central market for daily grade/size ground-truth.
