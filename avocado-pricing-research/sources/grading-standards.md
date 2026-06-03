# Avocado Grading & Size Standards — AU, Codex, UNECE

Sources report under different grade labels. This establishes a **canonical mapping** so any price row can be tagged with a consistent `(grade, size_count)` tuple. Variety: **Hass**.

---

## 1. Codex Standard — CODEX STAN 197-1995
- **Ref**: https://www.fao.org/input/download/standards/321/CXS_197e.pdf
- **Classes**: Extra · Class I · Class II.
- **Size by individual fruit weight (g)** (selected): 12 = 300–371 · 14 = 258–313 · 16 = 227–274 · 18 = 203–243 · 20 = 184–217 · 22 = 165–196 · 24 = 151–175 · 26 = 144–157 · 28 = 134–147 · 30 = 123–137.

## 2. UNECE FFV-42
- Same 3-class structure (Extra / I / II); size table structurally identical. Widely used by AU exporters to Asia.

## 3. Australian Industry Practice
- **Ref**: Business Queensland — "Harvesting avocados"; Avocados Australia / Infocado conventions.
- **Grades**: Premium (≈ Codex Extra + top Class I) · Class 1 (≈ Class I) · Class 2 (≈ Class II; processing/foodservice/lower-spec export).
- **Size = count per 5.5 kg carton**:

| Tray count | ≈ g/fruit | Tier |
|---|---|---|
| 16 | ≈340 | Jumbo (discounted) |
| 18 | ≈300 | **Premium band** |
| 20 | ≈275 | **Premium (sweet spot)** |
| 22 | ≈250 | **Premium band** |
| 24 | ≈225 | Mid |
| 26 | ≈210 | Mid |
| 28 | ≈195 | Small |
| 30 | ≈180 | Small / discount / export |

- **Premium pack-out**: **18–23 count** (highest $/kg domestic + SG). Domestic ideal 20–22.

## 4. Canonical Mapping (data model)
```
grade       ∈ {PREMIUM, CLASS_1, CLASS_2, UNGRADED}
size_count  ∈ {16,18,20,22,24,26,28,30, NULL}   # tray count per 5.5 kg carton
```

| Source label | Canonical grade | Notes |
|---|---|---|
| Extra (Codex/UNECE) | PREMIUM | |
| Class I | CLASS_1 | |
| Class II | CLASS_2 | |
| "Premium" (AU retail) | PREMIUM | |
| "Large/XL" (retail) | UNGRADED + infer size_count (Large ≈ 18–20) | grade unknown |
| Freshela / Tridge origin-lane | UNGRADED | grade rarely disclosed |
| SingStat HS 080440 unit value | UNGRADED | blended across grades/sizes |
| Importer quote ("18ct Premium ex-WA") | PREMIUM, size_count=18 | highest fidelity |

## 5. Why it matters
Two fruits of equal weight can differ >30% in price by grade; two fruits of equal grade differ similarly by tray count (SG pays a premium for uniform 18–22ct retail Hass; 28–30ct → foodservice discount). The SingStat blended unit value (~USD 3.4/kg, 2023) sits **between** AU Hass Premium 20ct (above) and Class 2 30ct (below) — capture grade and size separately or you misprice the arbitrage.
