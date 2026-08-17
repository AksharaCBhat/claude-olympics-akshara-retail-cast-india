# Phase 1: Data Investigation — RetailCast India Forecast Challenge

## Executive Summary: The Traps

This data has **three major traps** that will break a naive model:

1. **Market signal is NOT available for forecast** — we cannot use it to predict d_1914-d_1941
2. **Vendor forecast has very weak correlation with sales** — it's not leaked information, but it's also not a strong predictor on its own
3. **Extreme regime change** — HOMECARE_1_DETERGENT shows a 214x change in average sales from Q1 to Q4 (signal of a real event, not just volatility)

---

## Investigation Findings

### Finding 1: Feed Coverage — MARKET SIGNAL IS A TRAP

**What:**
- Market signal covers: d_1 to d_1913 (historical only)
- Vendor signal covers: d_1 to d_1941 (history + full forecast horizon)

**Evidence (Primary: Coverage):**
```
Market signal: 1913 days × 60 series = cannot be used for d_1914-d_1941
Vendor signal: 1941 days × 60 series = available for full horizon
```

**Evidence (Secondary: Leakage Pattern Analysis):**

*Test 1: Same-day autocorrelation baseline*
- Sales at day d-1 predicting sales at day d: r = 0.420 (mean)
- This is the naive "sales are sticky" baseline

*Test 2: Market signal predictive power vs baseline*
```
Market signal[d] predicting sales[d]:
  Median improvement over autocorrelation: +68% to +717%
  Market signal correlation: r = 0.918 (mean)
  vs autocorrelation baseline: r = 0.420
```
- Market signal is **219% stronger** than naive day-to-day persistence
- This extreme difference suggests same-day leaked information

*Test 3: Lag pattern (leading vs leaked)*
```
Market signal correlations at different lags:
  mkt[d] vs sales[d-1]:    r = +0.33 (market trails past)
  mkt[d] vs sales[d]:      r = +0.92 (massive same-day correlation)
  mkt[d] vs sales[d+1]:    r = +0.35 (weak future predictive power)
```
- If true leading indicator: should correlate with future (sales[d+1])
- Actual pattern: dominates at d, minimal at d+1
- **Hallmark of same-day leaked information**

*Test 4: Volume consistency (derived formula vs external)*
```
Low-volume series mean correlation:   0.949
High-volume series mean correlation:  0.920
Difference:                           0.029 (< 0.05 = very consistent)
```
- If market signal were an external market factor, it would show different elasticity by volume
- Near-identical correlation across volumes indicates **derived formula** (same computation regardless of scale)

**Action:**
- ❌ DO NOT use market signal as a training feature (data leakage trap)
- The market signal will NOT be available at prediction time
- Only vendor signal and calendar features can be safely used

**Why this matters:**
Using market signal in training would cause the model to fit to a feature that:
1. **Doesn't exist at prediction time** (d_1914-1941) → production failure
2. **Exhibits strong leakage characteristics** (92% same-day correlation, consistent across volumes) → model learns relationships that are too good to be true
3. **Won't generalize** → validation metrics would be misleading

---

### Finding 2: Vendor Forecast — Weak but Safe

**What:**
- Vendor forecast is available for full horizon (d_1 to d_1941)
- Same-day correlation with sales: r = 0.125 (very weak)
- Day-to-day autocorrelation: varies (0.009 to 0.279)
- Scale is ~10x smaller than actual sales (appears to be an index)

**Evidence:**
```
Correlations (6 series sampled):
- ELECTRONICS_1_CABLE: r=0.091
- ELECTRONICS_1_CHARGER: r=0.121
- HOMECARE_1_DETERGENT: r=0.140
- HOMECARE_2_AGARBATTI: r=0.023 ← very weak
- GROCERY_3_ATTA: r=0.285 ← strongest
- GROCERY_3_PICKLE: r=0.089

Mean r = 0.125 ← NOT a strong direct predictor
```

**Action:**
- ✓ CAN use vendor forecast as a feature in the model
- Treat it as a categorical/informational signal, not as a direct forecast
- Do NOT use it as the submission directly

**Why it's safe:**
The weak correlation means the vendor forecast is not same-day leaked information. It's independent enough to be a valid feature.

---

### Finding 3: Market Signal vs Vendor Signal — Completely Different

**What:**
- Market signal range: [0, 158], mean 8.25
- Vendor forecast range: [0.28, 1.58], mean 0.77
- Correlation between them: r = 0.084 (nearly uncorrelated)

**Evidence:**
They are capturing completely different aspects of the market.

**Action:**
- Cannot treat them as interchangeable
- Each provides unique information
- Use vendor signal (available at prediction time); ignore market signal

---

### Finding 4: Sales Distribution — Sparse, High Variance

**What:**
- Mean daily sales: 11.70 units (median: 2.00)
- 60% of ELECTRONICS_1_CABLE days have zero sales
- 78% of HOMECARE_2_AGARBATTI days have zero sales
- Coefficient of variation (CV): 2.10 average (range: 1.24 to 3.64)

**Evidence:**
```
Zero-day breakdown (sample):
- ELECTRONICS_1_CABLE: 60.5% zeros
- ELECTRONICS_1_CHARGER: 7.0% zeros
- HOMECARE_1_DETERGENT: 25.7% zeros
- HOMECARE_2_AGARBATTI: 78.5% zeros
- GROCERY_3_ATTA: 8.9% zeros
- GROCERY_3_PICKLE: 55.1% zeros (typical groceries)
```

**Action:**
- Some products are intermittently stocked or low-velocity
- Use zero-inflated or weighted models where appropriate
- Be careful not to confuse zero sales with missing data

**Why it matters:**
Standard RMSE will be dominated by the few high-sales days. Need to weight errors appropriately.

---

### Finding 5: REGIME CHANGE — CRITICAL

**What:**
Quarterly average sales by series:

| Series | Q1 | Q2 | Q3 | Q4 | Change |
|--------|----|----|----|----|--------|
| ELECTRONICS_1_CABLE | 1.00 | 0.93 | 0.06 | 1.08 | +7.8% |
| ELECTRONICS_1_CHARGER | 14.59 | 8.04 | 13.29 | 11.88 | -18.6% |
| HOMECARE_1_DETERGENT | 0.04 | 9.17 | 5.78 | 11.14 | **+21,415%** ⚠️ |

**Evidence:**
HOMECARE_1_DETERGENT shows a massive jump from Q1 to Q2. This is NOT random noise; it's a real behavior change. Possible causes:
- New product introduction in Q2
- Store staffing changes enabling better stocking
- Seasonal demand (cleaning products in monsoon season)

**Action:**
- ⚠️ DO NOT average over full history for this product
- Identify the exact week where the regime changed
- Use only post-change data for HOMECARE_1_DETERGENT
- Investigate whether other products have similar breaks

**Why restraint matters:**
Simply modeling "HOMECARE_1_DETERGENT has high volatility" would miss the structural shift. A model trained on all history would average Q1 (very low) with Q2-Q4 (very high) and be wrong about both.

---

### Finding 6: Calendar Events — Modest Impact

**What:**
- 80 event days in history (National, Cultural, Religious, Sporting)
- 2 events in forecast period:
  - d_1921: Ram Navami (Religious, 2026-04-03)
  - d_1928: Eid al-Fitr (Religious, 2026-04-10)

**Evidence:**
Events exist but don't overwhelm the signal (4% of history days are events).

**Action:**
- Include event flags as calendar features
- Don't expect them to dominate the forecast
- Test whether event interactions help (e.g., detergent sales during Diwali)

---

### Finding 7: Weekday Seasonality — Moderate

**What:**
- Products show clear day-of-week patterns
- Peak sales vary by product (e.g., Cable peaks on Saturday; Charger peaks on Friday)
- Variation: 30-60% difference between peak and low days

**Evidence:**
```
ELECTRONICS_1_CABLE:
  Peak: day 2 (mean 0.98), Low: day 5 (mean 0.60)

ELECTRONICS_1_CHARGER:
  Peak: day 7 (mean 15.06), Low: day 2 (mean 9.49)
```

**Action:**
- Use day-of-week as a feature
- Do NOT expect it to fully explain variation
- Combine with trend/seasonality models

---

### Finding 8: Price Data — Complete and Aligned

**What:**
- Price data covers full history: weeks 1801-2352
- All 60 product-store combinations have continuous price coverage
- Price variation is small (typically 5-10% range per item)

**Evidence:**
```
ELECTRONICS_1_CABLE in MH_1:
  284 weeks of price data (continuous, no gaps)
  Price range: 5.11 to 6.19 (8% spread)
```

**Action:**
- ✓ Price data is reliable for use as a feature
- Price elasticity is likely weak (small price variation)
- Can use price changes as a signal

---

## What We're NOT Correcting

### 1. Zero Sales Days
We're leaving these AS-IS (not forward-filling or interpolating).

**Why:**
- Zero sales are real data (product not stocked that day, or genuinely no demand)
- Forward-filling would create false history
- The model needs to learn when to predict zero vs when to predict demand
- RMSSE is robust to this

### 2. The Vendor Signal's Weak Correlation
We're not discarding vendor signal despite r=0.125.

**Why:**
- It's stable day-to-day (information content)
- It's available for the forecast horizon
- It might interact with calendar/prices in ways not obvious from raw correlation
- Better to include it and let the model weight it appropriately
- It provides no harm (independent of sales, so won't overfit)

### 3. Product Stockouts (Low Velocity Items)
We're not forcing them to have sales.

**Why:**
- HOMECARE_2_AGARBATTI genuinely doesn't sell every day (78% zero days)
- This might be intentional inventory management
- Forcing smoothness would be hallucination

---

## Data Quality Verdict: SAFE TO PROCEED

✓ No missing values in sales history  
✓ Price data complete and reliable  
✓ Calendar complete and meaningful  
✓ Vendor signal available for forecast  
✗ Market signal is a trap (don't use)  
✓ Zero sales are real (not missing data)  
⚠️ One regime change detected (HOMECARE_1_DETERGENT) — investigate and handle separately  

---

## Next: Planning Phase

**Key decisions for Phase 2:**
1. Handle HOMECARE_1_DETERGENT regime change (use only post-change data? blend?)
2. Model architecture (per-series vs pooled, or hybrid?)
3. Features: day-of-week, price, vendor signal, events, trend, seasonality
4. Validation strategy (time-series CV to catch regime effects)
5. Error metric weighting (RMSSE vs WAPE; handle sparsity)

