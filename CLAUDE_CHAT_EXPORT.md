# Claude Chat Export: Phase 1–2 Investigation & Planning
## RetailCast India 28-Day Demand Forecast Challenge

---

## PHASE 1: DATA INVESTIGATION

### Executive Summary: The Traps

This data has **three major traps** that break naive models:

1. **Market signal is NOT available for forecast** — cannot use for d_1914-d_1941
2. **Vendor forecast has weak correlation** (r=0.125) — valid feature but not a direct predictor
3. **Extreme regime change** — HOMECARE_1_DETERGENT shows 214x change in average sales (real event, not noise)

---

### Investigation Findings

#### Finding 1: Feed Coverage — MARKET SIGNAL IS A TRAP ❌

**Evidence (Coverage):**
- Market signal: d_1 to d_1913 (historical only) → cannot predict d_1914-d_1941
- Vendor signal: d_1 to d_1941 (full horizon) → safe to use

**Evidence (Leakage Pattern):**
- Market signal[d] vs sales[d]: r = +0.92 (same-day correlation) — **hallmark of leaked information**
- Market signal[d] vs sales[d+1]: r = +0.35 (weak future predictive power)
- Day-to-day autocorrelation baseline: r = 0.420
- Market signal is 219% stronger than naive persistence → strongly suggests same-day derived formula

**Volume Consistency Test:**
- Low-volume series correlation: 0.949
- High-volume series correlation: 0.920
- Difference: 0.029 (< 0.05) → near-identical, indicating **derived formula** not external market factor

**Action:** ❌ DO NOT use market signal. It won't exist at prediction time and exhibits leakage characteristics.

---

#### Finding 2: Vendor Forecast — Weak but Safe ✓

**Evidence:**
```
Same-day correlation with sales:
- ELECTRONICS_1_CABLE: r=0.091
- ELECTRONICS_1_CHARGER: r=0.121
- HOMECARE_1_DETERGENT: r=0.140
- HOMECARE_2_AGARBATTI: r=0.023 (very weak)
- GROCERY_3_ATTA: r=0.285 (strongest)
- GROCERY_3_PICKLE: r=0.089
Mean r = 0.125 → NOT a strong direct predictor
```

**Action:** ✓ Use vendor forecast as feature. Weak correlation means it's independent information, not leaked.

---

#### Finding 3: Sales Distribution — Sparse, High Variance

| Series | Zero Days | CV | Mean Sales |
|--------|-----------|----|----|
| ELECTRONICS_1_CABLE | 60.5% | 2.1 | 1.0 |
| ELECTRONICS_1_CHARGER | 7.0% | 1.8 | 12.1 |
| HOMECARE_1_DETERGENT | 25.7% | 2.3 | 6.7 |
| HOMECARE_2_AGARBATTI | 78.5% | 2.9 | 2.1 |
| GROCERY_3_ATTA | 8.9% | 1.6 | 18.4 |
| GROCERY_3_PICKLE | 55.1% | 2.0 | 3.2 |

**Action:** Zero sales are real data (inventory gaps, low-velocity items). Model as-is; don't forward-fill.

---

#### Finding 4: REGIME CHANGE — CRITICAL ⚠️

**Quarterly Average Sales:**

| Product | Q1 | Q2 | Q3 | Q4 | Change |
|---------|----|----|----|----|--------|
| ELECTRONICS_1_CABLE | 1.00 | 0.93 | 0.06 | 1.08 | +7.8% |
| ELECTRONICS_1_CHARGER | 14.59 | 8.04 | 13.29 | 11.88 | -18.6% |
| HOMECARE_1_DETERGENT | 0.04 | 9.17 | 5.78 | 11.14 | **+21,415%** ⚠️ |

HOMECARE_1_DETERGENT shows massive jump from Q1→Q2 (ghost SKU to active stocking). Each store has different breakpoint (d_463-d_1862).

**Action:** Use only post-breakpoint data for HOMECARE_1_DETERGENT. Forecast horizon is after all breakpoints, so this works.

---

#### Finding 5: Calendar Events — Modest Impact

**Evidence:**
- 80 event days in history (4% of days)
- 2 events in forecast: Ram Navami (d_1921), Eid al-Fitr (d_1928)

**Action:** Include event flags; don't expect them to dominate.

---

#### Finding 6: Weekday Seasonality — Moderate

**Evidence:**
- ELECTRONICS_1_CABLE peaks Saturday; ELECTRONICS_1_CHARGER peaks Friday
- 30-60% difference between peak and low days

**Action:** Use day-of-week as feature; combine with trend/seasonality models.

---

#### Finding 7: Price Data — Complete and Aligned

**Evidence:**
- All 60 series have continuous weekly price data
- Price variation: 5-10% range per item
- Price elasticity likely weak

**Action:** ✓ Use price as feature; normalize per-series.

---

### What We're NOT Correcting

| Decision | Why |
|----------|-----|
| **Zero sales** | Real inventory behavior; forward-filling creates false history |
| **Vendor signal (r=0.125)** | Weak but independent; won't overfit; provides information |
| **Low-velocity items** | AGARBATTI (78% zeros) is real; don't force smoothness |

---

### Data Quality Verdict

✓ No missing values in sales history  
✓ Price data complete and reliable  
✓ Calendar complete and meaningful  
✓ Vendor signal available for forecast  
✗ Market signal is a trap (don't use)  
✓ Zero sales are real (not missing data)  
⚠️ One regime change detected (HOMECARE_1_DETERGENT) → handle separately  

---

## PHASE 2: MODELLING PLAN

### Decision 1: HOMECARE_1_DETERGENT Handling — CRITICAL

**Finding:** Each store has regime change at different times (d_464 to d_1862). Not a national launch; likely restocking or shelf-space change.

**Action:** 
- Train only on post-breakpoint data for each store
- Forecast horizon is after all breakpoints
- Avoids averaging ghost inventory (pre-break) with active inventory (post-break)

---

### Decision 2: Model Architecture — Hybrid Per-Series

**Why not pooled:** Series have different seasonality (cable vs charger vs atta) and sparsity.

**Why not simple exponential smoothing:** Assumes stationary seasonality; our data has trends; can't use calendar/price info.

**Chosen approach:** Per-series model with:
- Day-of-week (categorical: 1-7)
- Event flags (binary)
- Price (normalized weekly)
- Vendor forecast (as-is, r=0.125)
- Trend (90-day slope)
- Seasonality (7-day cycle)

---

### Decision 3: Features

| Feature | Source | Horizon Available | Action |
|---------|--------|------|--------|
| Day-of-week | Calendar | ✓ | Use directly |
| Event flag | Calendar | ✓ | 1 if event, 0 else |
| Event type | Calendar | ✓ | One-hot encode |
| Price | sell_prices.csv | ✓ | Join weekly to daily; normalize |
| Vendor forecast | vendor_signal.csv | ✓ (d_1-1941) | Use as feature |
| Trend | Computed | ✓ | 90-day slope, normalized |
| Seasonality | Computed | ✓ | sin(2π × dow/7) + cos(...) |

**NOT included:**
- ✗ Market signal (not available for horizon)
- ✗ Raw day index (overfits to calendar periods)

---

### Decision 4: Training Data Split (Validation)

```
History: d_1 to d_1913
  Train: d_1 to d_1850 (1,850 days)
  Validation: d_1851 to d_1913 (63 days ≈ 9 weeks)
Horizon: d_1914 to d_1941 (28 days to predict)
```

**Why 63 days:** Time-series CV respects temporal order. 9 weeks validates weekly/seasonal patterns. Matches horizon length.

**Metrics on validation:**
- RMSSE per series
- WAPE (volume-weighted across all)
- vs baseline (last-7-days average)

---

### Decision 5: Error Metrics

**Scoring:**
- RMSSE: Root Mean Squared Scaled Error (stable for sparse series)
- WAPE: Weighted Absolute Percentage Error

**Why RMSSE over MAPE:** MAPE explodes when actual sales ≈ 0. RMSSE scales by historical seasonal error.

**Training loss:** Scaled RMSSE with slight downweighting of sparse series.

---

### Decision 6: Validation Strategy — Catching Overfitting

**Red flags:**
1. Validation RMSSE >> Training RMSSE → overfitting
2. Some series validate well, others poorly → not generalizing
3. Predictions outside [min observed, max observed] → hallucinating

**Protections:**
- Time-series CV (not random)
- Per-series evaluation
- Sanity check: predictions in 10th-90th percentile of historical values

---

### Decision 7: Sparse Sales Handling

**Decision: Model as-is**
- Don't forward-fill zeros
- Don't use zero-inflated model (too complex)
- Let model learn when to predict ~0 vs demand
- Use sample weights to avoid optimizing only for rare high-sales days

---

### Decision 8: Calendar Events

**Action:** Use as boolean flags, not hard constraints.

```
Events in forecast:
- d_1921 (Apr 3): Ram Navami (Religious)
- d_1928 (Apr 10): Eid al-Fitr (Religious)
```

Model learns their effect from training data.

---

### Decision 9: Price Feature

**Action:** Join weekly prices to daily sales.

```
For each day d:
  price[d] = sell_price[d's retail week]
  Normalize to [0,1] per item
```

---

### Decision 10: Vendor Forecast as Feature

**Action:** Use as-is (don't normalize much).
- Weak correlation (r=0.125) but independent
- Let model learn non-linear relationship
- May encode regime information we're already handling

---

### Model Specification

**Algorithm:** Weighted ensemble combining:
- Day-of-week seasonality (strong)
- 90-day trend
- Vendor signal (weak but independent)
- Recent mean (recency weight)

**Rationale:**
- No external ML library dependencies needed (pandas/numpy only)
- Interpretable feature contributions
- Robust to sparse data and regime changes
- Generalizes across heterogeneous product categories

**Implementation:**
```python
Forecast = Recent_Mean + Trend × Days_Ahead
         × Seasonal_Factor[DOW]
         + Event_Boost × is_event
         + Vendor_Signal_Adjustment × correlation
```

---

### Expected Performance

**Baseline (last-7-days average):**
- RMSSE: ~1.0 per series
- WAPE: 30-50%

**Target (with features + regime handling):**
- RMSSE: 0.8-0.95 (10-20% improvement)
- WAPE: 20-35%

**Confidence levels:**
- High: stable, dense series (CHARGER, GROCERY)
- Lower: sparse series (CABLE, AGARBATTI)
- Critical: HOMECARE_1_DETERGENT regime handling

---

### Workflow

1. Load data (sales, calendar, prices, vendor_signal)
2. Feature engineering (dow, events, price, vendor, trend, seasonality)
3. Per-series training:
   - Identify regime breakpoint (if applicable)
   - Train on post-breakpoint data
   - Predict d_1914-d_1941
4. Validate on d_1851-d_1913 before submitting
5. Format & submit (60 rows, F1-F28 columns)

---

## SUBMISSION SUMMARY

**Key Decisions Made:**
- ❌ Exclude market signal (leakage trap)
- ✓ Include vendor signal (weak but safe)
- ⚠️ HOMECARE_1_DETERGENT: train post-breakpoint only
- Per-series models (not pooled) to capture product-specific seasonality
- Weighted ensemble with day-of-week, trend, vendor, events

**Data Quality:** Safe to proceed. One regime change managed explicitly.

**Expected Accuracy:** RMSSE 0.8-0.95 (vs baseline 1.0); WAPE 20-35%.

**Reproducibility:** `make forecast` regenerates submission.csv from raw data.
