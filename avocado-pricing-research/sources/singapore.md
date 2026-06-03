# Singapore — Wholesale / Import Hass Avocado Pricing Sources

Scope: wholesale at Pasir Panjang Wholesale Centre (PPWC), CIF import unit values, retail as a daily proxy. Variety: **Hass**.

Context: SG imports ~5.8 kt/yr (2023, ~USD 20 M). Peak import window **March–September**. Competing origins for AU Hass: **Peru, Mexico, New Zealand, Chile, Kenya, Colombia**. HS code: **080440**. Singapore levies customs duty on only liquor/tobacco/vehicles/petroleum — **fresh produce is duty-free** (and zero under SAFTA); 9% GST at import is recoverable for registered importers (cashflow, not margin cost).

---

## 1. SingStat / Singapore Customs TradeStats
- **URLs**: https://www.singstat.gov.sg · https://tablebuilder.singstat.gov.sg · https://www.customs.gov.sg
- **Data**: Monthly import value (SGD CIF) + volume (kg) under HS 080440 by partner country → per-kg unit value per origin lane. **Best free benchmark** for AU-vs-PE-vs-MX landed pricing.
- **Grade/size**: None (whole HS category). **Frequency**: Monthly, ~4–6 wk lag. **Access**: Free, official. **Reliability**: 5/5.
- **Retrieval**: Table Builder → Merchandise Trade → HS 080440 → CSV.

## 2. UN Comtrade / ITC TradeMap — HS 080440 into Singapore
- **URLs**: https://comtradeplus.un.org · https://www.trademap.org
- **Data**: Same flows, longer history, easy cross-country comparison. **Access**: free (Comtrade key / TradeMap registration). **Reliability**: 5/5.

## 3. SFA — Pasir Panjang Wholesale Centre (PPWC)
- **URL**: https://www.sfa.gov.sg/wholesale-markets-fishery-ports/wholesale-markets/information-on-pasir-panjang-wholesale-centre
- **Data**: Operational/regulatory info + importer directory. **No price bulletin.** **Reliability**: 5/5 regulatory, 0/5 pricing.

## 4. Tridge — Singapore Fresh Avocado
- **URL**: https://www.tridge.com/market-overview/fresh-avocado (filter SG)
- **Data**: Daily wholesale + origin breakdown. **Access**: teaser free; full/API paid (~USD 3k–15k/yr/seat). **Reliability**: 3–4/5.

## 5. Mintec / Expana
- **URL**: https://www.mintecglobal.com
- **Data**: Mintec Benchmark Prices across fresh produce. **Access**: paid enterprise, per-seat (low-5-figure USD/yr typical). **Reliability**: 5/5.

## 6. Agronometrics
- **URL**: https://www.agronometrics.com
- **Data**: Primarily **US** (USDA Market News) daily Hass — global price anchor, not SG-native. **Access**: 14-day trial then paid. **Reliability**: 4/5 (US).

## 7. IndexBox — Singapore Avocado Report
- **URL**: https://www.indexbox.io/search/avocado-price-singapore/
- **Data**: Aggregated SG report. **Access**: paid per report (~USD 1–3k). **Reliability**: 3/5.

## 8. Freshela Exporters — Singapore Avocado Prices
- **URL**: https://www.freshelaexporters.com/avocado/prices/singapore/
- **Data**: Monthly SG wholesale indicative by origin. **Access**: Free. **Reliability**: 3/5.

## 9. Selina Wamucii — Singapore Avocado Prices
- **URL**: https://www.selinawamucii.com/insights/prices/singapore/avocados/
- **Data**: Daily indicative range. **Access**: Free. **Reliability**: 2/5.

## 10. Direct PPWC Importers (relationship-gated, highest fidelity)
- **Examples**: Vitafresh (https://vitafresh.com.sg), SFI Foods, Ban Choon Marketing (https://www.banchoon.com), YaYa Papaya (https://yayapapaya.com.sg).
- **Data**: Quote-level daily prices by variety/grade/tray size/origin/pack — the **only** way to get grade+size-resolved daily SG wholesale without a paid aggregator. **Reliability**: 5/5 (talk to 2–3).

## 11. SG Retail Scrape Proxy
- **URLs**: https://www.fairprice.com.sg · https://www.lazada.sg/shop-groceries-redmart/ · https://coldstorage.com.sg
- **Data**: Daily retail $/unit by size/grade label. **Access**: free, ToS-dependent. **Reliability**: 3/5 as wholesale proxy.

---

## Recommended free + low-cost starting kit
1. **SingStat HS 080440** monthly CIF (free, structural). 2. **Daily SG retail scrape** (free tactical). 3. **2–3 PPWC importer relationships** (weekly grade-resolved). 4. **Tridge Premium** if budget supports daily aggregated wholesale.
