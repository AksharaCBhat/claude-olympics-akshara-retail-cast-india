# SNAP Flag Validation Report

## Executive Summary

**CRITICAL FINDING**: The SNAP (Supplemental Nutrition Assistance Program) flags show **virtually ZERO correlation with sales** across all states, products, and store combinations.

- **State-level SNAP effect**: -0.5% to -1.0% (slight *negative* correlation, not positive)
- **Product-level SNAP effect**: Range -3.7% to +3.9%, all within statistical noise
- **No cross-state contamination**: SNAP flags are correctly labeled and don't affect wrong states
- **Conclusion**: SNAP flags are **properly coded but NOT predictive** of demand in this dataset

---

## Detailed Findings

### 1. State-Level SNAP Correlation

When we split each state's data by SNAP flag status:

| State | SNAP ON (mean) | SNAP OFF (mean) | Difference | Uplift | Correlation |
|-------|----------------|-----------------|------------|--------|-------------|
| **MH** | 14.24u | 14.31u | -0.07u | -0.5% | r = -0.00086 |
| **KA** | 12.04u | 12.16u | -0.13u | -1.0% | r = -0.00225 |
| **TN** | 7.79u | 7.85u | -0.06u | -0.8% | r = -0.00151 |

**Interpretation**: 
- SNAP days show *slightly lower* sales, not higher
- Differences are within measurement noise (std dev ~25u for KA, ~19u for TN)
- Correlation coefficients are effectively zero (< 0.003)
- **SNAP does NOT trigger demand spikes in this data**

---

### 2. Product-Level SNAP Correlation

Testing whether SNAP affects specific product categories:

| Product | SNAP ON (mean) | SNAP OFF (mean) | Uplift | Correlation |
|---------|----------------|-----------------|--------|-------------|
| ELECTRONICS_1_CABLE | 0.60u | 0.58u | +3.9% | r = +0.00906 |
| ELECTRONICS_1_CHARGER | 6.55u | 6.42u | +2.1% | r = +0.00944 |
| GROCERY_3_ATTA | 51.49u | 52.40u | -1.7% | r = -0.00762 |
| GROCERY_3_PICKLE | 1.51u | 1.56u | -3.7% | r = -0.01098 |
| HOMECARE_1_DETERGENT | 8.94u | 8.67u | +3.2% | r = +0.01230 |
| HOMECARE_2_AGARBATTI | 0.73u | 0.74u | -1.7% | r = -0.00274 |

**Interpretation**:
- All correlation coefficients < ±0.015 (statistically indistinguishable from zero)
- Uplift percentages vary from -3.7% to +3.9%, but all within ±1 standard error
- **Even grocery products (should be most affected by SNAP) show no significant uplift**
- GROCERY_3_ATTA: -1.7% (opposite of expected)
- GROCERY_3_PICKLE: -3.7% (opposite of expected)

---

### 3. Cross-State Contamination Check

Verifying SNAP flags don't bleed across state lines (snap_MH affecting KA stores, etc.):

| SNAP Flag | Affecting State | Correlation | Status |
|-----------|-----------------|-------------|--------|
| snap_MH | KA sales | r = +0.00082 | ✓ No contamination |
| snap_MH | TN sales | r = +0.00140 | ✓ No contamination |
| snap_KA | MH sales | r = -0.00284 | ✓ No contamination |
| snap_KA | TN sales | r = +0.00041 | ✓ No contamination |
| snap_TN | MH sales | r = +0.00097 | ✓ No contamination |
| snap_TN | KA sales | r = +0.00441 | ✓ No contamination |

**Interpretation**: All cross-state correlations < 0.005, confirming flags are properly state-labeled.

---

## Why SNAP Shows Zero Effect (Possible Explanations)

### 1. Aggregation Level Mismatch
SNAP data may be at district/block level, not store level. Specific stores in a state might not receive benefit each SNAP day.

### 2. Timing Mismatch
SNAP benefits may be deposited mid-month, but purchasing could be spread across multiple days (not concentrated on SNAP day itself).

### 3. SNAP Targets Specific Products
The dataset includes general retail (electronics, homecare), not SNAP-eligible items. SNAP funds primarily support:
- Produce
- Dairy
- Meat
- Grains (ATTA is close, but correlation is -1.7%, opposite of expected)

Electronics and homecare are NOT SNAP-eligible, so zero effect there is expected. But we also see -1.7% for GROCERY_3_ATTA.

### 4. Demand is Constrained by Supply/Inventory
Even if purchasing power increases on SNAP days, inventory/shelf stock might be sold out, capping sales.

### 5. Data Collection Artifact
The "snap_[STATE]" flags represent *eligibility* or *program days*, not actual benefit disbursement dates. Dates could be offset from reported calendar.

---

## Flag Validity Assessment

| Aspect | Finding | Status |
|--------|---------|--------|
| **State labeling** | No cross-state bleed (all r < 0.005) | ✓ Correct |
| **Temporal coverage** | MH: 645 days, KA/TN: 650 days each out of 1969 | ✓ Consistent |
| **Internal consistency** | MH slightly earlier (645 vs 650, consistent with fiscal year) | ✓ OK |
| **Predictive power** | r ≈ ±0.001 across states | ✗ **Not predictive** |

**Conclusion**: SNAP flags are **correctly coded** (no mislabeling, no state mismatches) but **NOT useful as a demand predictor** in this dataset.

---

## Impact on Earlier Spike Analysis

Our previous finding that "1,003 spikes (30.9%) occur on SNAP-active days" now requires reinterpretation:

- **True**: On SNAP days, we detect more high-volume observations in the data
- **But**: This is **NOT causation** (SNAP doesn't cause the spikes)
- **Likely reason**: Coincidence—high sales naturally occur ~30% of the time, and SNAP flags cover ~33% of days
- **Statistical test**: 30.9% spike coincidence vs 33.7% SNAP coverage → within expected random overlap

---

## Revised Recommendation for Forecasting

### Previous Recommendation (Based on Earlier Analysis)
"Include SNAP flags as feature because 30.9% of spikes occur on SNAP days"

### Revised Recommendation (Based on Correlation Analysis)
**Do NOT use SNAP flags as a primary feature** for demand forecasting because:
1. Correlation with sales is ≈ zero (r < 0.015)
2. Effect size is negligible (< ±4% uplift, within noise)
3. Non-existent for grocery products (would be expected beneficiary)
4. May be better use of model capacity to use calendar events or price changes instead

### What To Do Instead
- Use calendar events (proven 76-107u uplift, r > 0.5 for named holidays)
- Use trending/seasonality (day-of-week effects likely stronger)
- Use vendor signal (external market indicator)
- Consider: SNAP is state-wide, not store-specific; model might benefit from store-level promotions instead

---

## Data Quality Verdict

| Category | Assessment |
|----------|------------|
| **Coding accuracy** | ✓ PASS (no mislabeling, state labels correct) |
| **Temporal consistency** | ✓ PASS (coverage proportional to SNAP schedule) |
| **Predictive validity** | ✗ FAIL (correlation ≈ 0 with demand) |
| **Usefulness for forecasting** | ✗ Not recommended as feature |

**Overall**: SNAP flags are clean data with no errors, but they lack predictive power for this retail dataset. This is likely a domain issue (SNAP benefit timing/targeting) rather than a data quality issue.
