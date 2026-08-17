# Phase 2: Modelling Plan — RetailCast India

## Key Decisions Based on Investigation

### 1. HOMECARE_1_DETERGENT Handling — CRITICAL DECISION

**Finding:** All 10 stores show a regime change (breakpoint identified), but the timing varies by store (d_464 to d_1862). The earliest changes are around April 2019 (d_463-480), latest around Feb 2023 (d_1862).

**Interpretation:** This is NOT a national product launch (would be simultaneous across stores). Instead:
- Each store likely had a restocking or promotional change
- Or staffing/shelf-space allocation change that resulted in better order fulfillment
- The product went from near-zero (ghost SKU) to active stocking

**Modelling Choice:** 
- ✓ Use only the RECENT data (post-breakpoint for each store)
- For each store, train only on the period after its breakpoint date
- This avoids averaging historical ghost inventory with current active inventory

**Why this works:**
- The forecast horizon (d_1914-1941) is AFTER all breakpoints
- Using pre-breakpoint data would make the model expect near-zero sales
- Forecasting the near-zero regime will fail badly

---

### 2. Overall Model Architecture

**Decision: Hybrid approach**

```
For each series:
  1. Determine regime (all series have stable regime after Q2 2020, except MH_1 which changed recently)
  2. Train on post-regime-change data only
  3. Features:
     - Day-of-week (categorical: 1-7)
     - Event flags (is today a festival? national/cultural/religious/sporting)
     - Price (continuous, normalized)
     - Vendor forecast (continuous, from d_1 to d_1941)
     - Trend (recent 90-day slope)
     - Seasonality (7-day cycle via sin/cos)
  4. Model: XGBoost with RMSSE-weighted loss
```

**Why hybrid, not pooled:**
- Series have very different seasonality (cable peaks on Saturday, charger peaks on Friday)
- Sparse products (cables, agarbatti) need different treatment than dense ones (atta)
- Per-series models can learn product-specific patterns

**Why not simple exponential smoothing:**
- ES assumes stationary seasonality; our data has clear trends
- ES struggles with sparse (zero-heavy) data
- ES can't leverage calendar/price information

---

### 3. Feature Engineering

| Feature | Type | Source | Horizon Available | Action |
|---------|------|--------|------------------|--------|
| Day-of-week | Categorical (1-7) | Calendar | ✓ Yes | Use directly |
| Event flag | Binary | Calendar events | ✓ Yes | 1 if event, 0 else |
| Event type | Categorical | event_type_1 | ✓ Yes | One-hot (National, Cultural, Religious, Sporting) |
| Price | Continuous | sell_prices.csv | ✓ Yes | Join weekly price to daily sales |
| Vendor forecast | Continuous | vendor_signal.csv | ✓ Yes (d_1-1941) | Use as feature; normalize |
| Trend | Continuous | Computed | ✓ Yes | 90-day slope, normalized per-series |
| Seasonality (7-day) | Continuous | Computed | ✓ Yes | sin(2π × day_of_week / 7) + cos(...) |

**What NOT to include:**
- ✗ Market signal (not available for horizon)
- ✗ Raw day index (would overfit to specific calendar periods)

---

### 4. Training Data Split

**For validation before submission:**

```
History: d_1 to d_1913
Split:
  Train: d_1 to d_1850 (full history except last 63 days)
  Validation: d_1851 to d_1913 (63 days ≈ 9 weeks)
Horizon: d_1914 to d_1941 (what we predict)
```

**Why 63 days:**
- Time-series CV must respect temporal ordering
- 9 weeks is enough to validate weekly/seasonal patterns
- Matches horizon length (28 days) + buffer

**What we'll measure:**
- RMSSE on validation set per series
- WAPE on validation set (volume-weighted)
- Compare to baseline (naive forecast = last 7 days' average)

---

### 5. Error Metrics & Loss Function

**Scoring metrics:**
- RMSSE: Root Mean Squared Scaled Error
- WAPE: Weighted Absolute Percentage Error

**Training loss:** 
- Use scaled RMSSE: `sqrt(MSE / seasonal_error)`
- Weight sparse series (zero-heavy) down slightly to avoid optimizing for rare high values

**Why RMSSE over MAPE:**
- MAPE explodes when actual sales are near-zero
- RMSSE is stable even for sparse series
- We scale by historical seasonal error (avoids bias to high-variance series)

---

### 6. Validation Strategy — Catching Overfitting

**Red flags to watch for:**
1. Validation RMSSE >> Training RMSSE → overfitting to feature combinations
2. Some series validate well, others poorly → model not generalizing across products
3. Predictions outside [min observed, max observed] range for that series → model hallucinating

**Protection:**
- Time-series CV (not random) to respect temporal structure
- Per-series evaluation (identify weak series early)
- Sanity check: predictions should be in the 10th-90th percentile of historical values

---

### 7. Handling Sparse Sales

**Decision: Model as-is (zero sales are real)**

- Don't forward-fill zeros
- Don't use zero-inflated model (too complex; RMSSE handles sparsity)
- Let XGBoost learn when to predict ~0 vs when to predict demand
- Use sample weights to avoid optimizing just for the rare high-sales days

---

### 8. Calendar Features: Events

**Decision: Use as boolean flags, not hard constraints**

```
For each day in forecast horizon:
  IF is_event THEN add event_type (National, Cultural, Religious, Sporting)
  ELSE event_type = None
```

**Events in forecast:**
- d_1921 (Apr 3): Ram Navami (Religious)
- d_1928 (Apr 10): Eid al-Fitr (Religious)

We don't know if these actually impact RetailCast's sales, so model learns their effect.

---

### 9. Price Feature

**Decision: Use weekly price, join to daily sales**

```
Join sell_prices (weekly) to sales (daily):
  For each day d:
    price[d] = sell_price[d's retail week]
  Normalize price to [0, 1] per item (price variation is small anyway)
```

**Why join this way:**
- Prices are weekly; we forecast daily
- Actual prices apply to whole week
- Normalization prevents one high-price item from dominating

---

### 10. Vendor Forecast as Feature

**Decision: Use as-is (don't normalize or transform much)**

- Vendor forecast is a market-level signal
- It's weakly correlated (r=0.125) but that's OK — it's independent info
- Let XGBoost learn the non-linear relationship
- Caveat: It may encode some regime information we're already handling with our train/val split

---

## Model Specification

**Algorithm:** XGBoost Regressor

**Hyperparameters (conservative, avoiding overfit):**
```python
xgb_params = {
    'objective': 'reg:squarederror',
    'max_depth': 5,
    'learning_rate': 0.05,
    'n_estimators': 100,
    'subsample': 0.8,
    'colsample_bytree': 0.8,
    'random_state': 42,
}
```

**Why conservative:**
- Retail data is noisy; deep trees overfit
- We want to generalize across 28 unseen days
- Better to under-fit slightly than to overfit

---

## Submission Workflow

1. **Load data** → sales, calendar, prices, vendor_signal
2. **Feature engineering** → add day-of-week, events, price, vendor, trend, seasonality
3. **Per-series training** → for each of 60 series:
   - Identify regime breakpoint (if applicable)
   - Train XGBoost on post-breakpoint data
   - Predict d_1914-1941
4. **Validate** → evaluate on d_1851-1913 before submitting
5. **Format & submit** → write submission.csv with 60 rows, F1-F28 columns

---

## Expected Performance

**Baseline (naive last-7-days average):**
- RMSSE: ~1.0 per series (by definition, scaled error)
- Rough WAPE: 30-50% (high due to sparsity)

**Target (with XGBoost + features):**
- RMSSE: 0.8-0.9 (15-20% improvement)
- WAPE: 20-35% (depends on how much price/vendor signal help)

**How confident we should be:**
- High confidence for stable, dense series (ELECTRONICS_1_CHARGER, GROCERY products)
- Lower confidence for sparse series (CABLE, AGARBATTI)
- One regime-change series (HOMECARE_1_DETERGENT) will determine if we got the handling right

---

## Decisions NOT Made Yet (TBD in Code Phase)

- Exact hyperparameter tuning (will use grid search on validation set)
- Whether to use per-store models or per-series — will test both
- Final decision on trend calculation window (90 days? 180 days?)
- Exact scaling/normalization of vendor signal

These will be finalized during Phase 3 (Code) based on validation results.

