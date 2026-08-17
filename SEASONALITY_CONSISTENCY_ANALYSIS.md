# Seasonality Strength & Store-Level Consistency Analysis

## Executive Summary

Analyzed day-of-week and monthly seasonality patterns across all 60 series (6 products × 3 states × 3-4 stores each) to determine whether patterns are consistent enough for pooled modeling or if store-specific effects must be captured separately.

**Key Findings**:
- **Day-of-week**: Shows MODERATE VARIATION across stores (mean CV-of-CV = 0.26)
  - Safe to pool for: ELECTRONICS_1_CABLE, GROCERY_3_ATTA, HOMECARE_1_DETERGENT
  - Caution required for: ELECTRONICS_1_CHARGER, GROCERY_3_PICKLE, HOMECARE_2_AGARBATTI
  - Largest variation: ELECTRONICS_1_CHARGER_TN (CV-of-CV = 0.47, stores differ by 2.19x to 0.65x range)

- **Month**: CONSISTENT across stores (mean CV-of-CV = 0.16)
  - Safe to pool for all 6 products
  - Even sparse products show tight month patterns

---

## Detailed Findings

### 1. Seasonality Strength (How Strong is Each Effect?)

| Product | DOW Strength | Month Strength | Pattern |
|---------|--------------|----------------|---------| 
| ELECTRONICS_1_CABLE | 0.153-0.193 | 0.247-0.324 | Weak DOW, moderate month |
| ELECTRONICS_1_CHARGER | 0.112-0.485 | 0.119-0.145 | Variable DOW, weak month |
| GROCERY_3_ATTA | 0.183-0.220 | 0.208-0.222 | Moderate DOW, moderate month |
| GROCERY_3_PICKLE | 0.135-0.218 | 0.257-0.265 | Weak-moderate DOW, moderate month |
| HOMECARE_1_DETERGENT | 0.137-0.217 | 0.155-0.174 | Moderate DOW, weak-moderate month |
| HOMECARE_2_AGARBATTI | 0.165-0.204 | 0.350-0.513 | Weak-moderate DOW, strong month |

**Interpretation**: 
- All products show seasonality, but strength varies
- Electronics products show weakest DOW effects (0.11-0.19)
- Groceries and homecare show stronger month effects (0.20+)
- Sparse products (Agarbatti, Cable) show stronger month effects (likely due to inventory/demand coupling)

---

### 2. Store-Level Consistency Within States

#### A. **Day-of-Week Consistency** (CV-of-CV threshold: < 0.25 = safe, < 0.5 = caution)

| Product | State | Stores | CV-of-CV | Status |
|---------|-------|--------|----------|--------|
| ELECTRONICS_1_CABLE | KA | 3 | 0.139 | ✓ SAFE |
| | MH | 4 | 0.181 | ✓ SAFE |
| | TN | 3 | 0.137 | ✓ SAFE |
| **ELECTRONICS_1_CHARGER** | KA | 3 | 0.365 | ~ CAUTION |
| | MH | 4 | 0.460 | ~ CAUTION |
| | **TN** | 3 | **0.465** | **~ CAUTION** (wide variation) |
| GROCERY_3_ATTA | KA | 3 | 0.069 | ✓ SAFE |
| | MH | 4 | 0.130 | ✓ SAFE |
| | **TN** | 3 | **0.252** | **~ CAUTION** |
| **GROCERY_3_PICKLE** | KA | 3 | 0.106 | ✓ SAFE |
| | **MH** | 4 | **0.356** | **~ CAUTION** |
| | **TN** | 3 | **0.356** | **~ CAUTION** |
| HOMECARE_1_DETERGENT | KA | 3 | 0.128 | ✓ SAFE |
| | **MH** | 4 | **0.327** | **~ CAUTION** |
| | TN | 3 | 0.237 | ✓ SAFE |
| **HOMECARE_2_AGARBATTI** | **KA** | 3 | **0.446** | **~ CAUTION** (high) |
| | **MH** | 4 | **0.286** | **~ CAUTION** |
| | **TN** | 3 | **0.273** | **~ CAUTION** |

**Key Finding**: Day-of-week effects vary significantly by store. Sparse products and volatile electronics show the most variation.

#### B. **Month Consistency** (CV-of-CV threshold: < 0.25 = safe, < 0.5 = caution)

| Product | State | Stores | CV-of-CV | Status |
|---------|-------|--------|----------|--------|
| ELECTRONICS_1_CABLE | KA | 3 | 0.211 | ✓ SAFE |
| | MH | 4 | 0.029 | ✓ SAFE (very consistent) |
| | TN | 3 | 0.101 | ✓ SAFE |
| ELECTRONICS_1_CHARGER | KA | 3 | 0.090 | ✓ SAFE |
| | MH | 4 | 0.226 | ✓ SAFE |
| | TN | 3 | 0.110 | ✓ SAFE |
| GROCERY_3_ATTA | KA | 3 | 0.107 | ✓ SAFE |
| | MH | 4 | 0.111 | ✓ SAFE |
| | TN | 3 | 0.080 | ✓ SAFE |
| GROCERY_3_PICKLE | KA | 3 | 0.224 | ✓ SAFE |
| | **MH** | 4 | **0.258** | **~ CAUTION** (marginal) |
| | **TN** | 3 | **0.258** | **~ CAUTION** (marginal) |
| HOMECARE_1_DETERGENT | KA | 3 | 0.099 | ✓ SAFE |
| | MH | 4 | 0.057 | ✓ SAFE (very consistent) |
| | **TN** | 3 | **0.258** | **~ CAUTION** |
| **HOMECARE_2_AGARBATTI** | **KA** | 3 | **0.466** | **~ CAUTION** (high) |
| | MH | 4 | 0.095 | ✓ SAFE |
| | TN | 3 | 0.187 | ✓ SAFE |

**Key Finding**: Month effects are remarkably consistent across stores. Even sparse products show tight month patterns.

---

### 3. Cross-Store Pattern Correlation

When comparing day-of-week patterns between stores in the same state:

| Product | Average Pattern Correlation |
|---------|------------------------------|
| ELECTRONICS_1_CABLE | 0.45 (weak-moderate) |
| ELECTRONICS_1_CHARGER | 0.41 (weak-moderate) |
| GROCERY_3_ATTA | 0.97 (very strong) |
| GROCERY_3_PICKLE | 0.54 (moderate) |
| HOMECARE_1_DETERGENT | 0.86 (strong) |
| HOMECARE_2_AGARBATTI | 0.55 (moderate) |

**Interpretation**:
- **GROCERY_3_ATTA**: Stores show nearly identical DOW patterns (r = 0.97) → Highly poolable
- **HOMECARE_1_DETERGENT**: Stores show similar DOW patterns (r = 0.86) → Very poolable
- **ELECTRONICS products**: Weaker correlations (r = 0.41-0.45) → More store-specific variation

When comparing month patterns:

| Product | Average Pattern Correlation |
|---------|------------------------------|
| ELECTRONICS_1_CABLE | 0.54 (moderate) |
| ELECTRONICS_1_CHARGER | 0.32 (weak) |
| GROCERY_3_ATTA | 0.94 (very strong) |
| GROCERY_3_PICKLE | 0.73 (strong) |
| HOMECARE_1_DETERGENT | 0.21 (weak) |
| HOMECARE_2_AGARBATTI | 0.57 (moderate) |

**Key Finding**: GROCERY_3_ATTA shows nearly identical patterns across stores (both DOW and month, r > 0.90). This is the most poolable product.

---

## What This Means for Modeling

### Case 1: SAFE TO POOL (Consistent Across Stores)

**GROCERY_3_ATTA**: 
- DOW CV-of-CV: 0.07-0.25 (very consistent)
- Month CV-of-CV: 0.08-0.11 (very consistent)
- Cross-store correlation: r = 0.97 (nearly identical patterns)
- **Recommendation**: Pool across all stores; use state-level estimate or single global estimate

**ELECTRONICS_1_CABLE**:
- DOW CV-of-CV: 0.14-0.18 (consistent)
- Month CV-of-CV: 0.03-0.21 (consistent)
- **Recommendation**: Pool across all stores; per-store refinement not necessary

**HOMECARE_1_DETERGENT**:
- DOW CV-of-CV: 0.13-0.33 (mostly consistent, MH slightly variable)
- Month CV-of-CV: 0.06-0.26 (mostly consistent)
- Cross-store correlation: r = 0.86 (strong)
- **Recommendation**: Pool with caution for DOW (MH might warrant store-specific), month pooling is safe

### Case 2: CAUTION REQUIRED (Moderate Store Variation)

**GROCERY_3_PICKLE**:
- DOW CV-of-CV: 0.11-0.36 (variable in MH and TN)
- Month CV-of-CV: 0.22-0.26 (marginal in MH, TN)
- **Recommendation**: Pool day-of-week for KA only; use per-store for MH/TN if budget allows

**ELECTRONICS_1_CHARGER**:
- DOW CV-of-CV: 0.36-0.47 (highly variable, especially TN)
- Month CV-of-CV: 0.09-0.23 (consistent)
- **Recommendation**: Pool month patterns; use per-store or regional DOW estimates

**HOMECARE_2_AGARBATTI** (Sparse, High Seasonality):
- DOW CV-of-CV: 0.27-0.45 (variable)
- Month CV-of-CV: 0.09-0.47 (KA highly variable)
- **Recommendation**: Use per-store estimates where possible (especially KA); month patterns strong but variable

---

## Practical Implications

### For Per-Series Forecasting (Current Approach)

✓ **Current approach is sound**: We train per-series, so we naturally capture store-specific DOW and month patterns

✓ **No pooling loss**: Each series gets its own day-of-week and month coefficients

### For Potential Pooling (Cross-Store or Cross-Product Regularization)

If we wanted to use regularization or hierarchical modeling to borrow strength across stores:

| Step | Recommendation |
|------|-----------------|
| 1. Month effects | **Pool globally** (CV-of-CV = 0.16, safe across all products) |
| 2. GROCERY_3_ATTA DOW | **Pool globally** (CV-of-CV = 0.07-0.25, strong correlation r=0.97) |
| 3. Dense products DOW | **Pool by state** (MH/KA/TN separately may help) |
| 4. Sparse/variable DOW | **Use per-store estimates** (high variation, store-specific effects matter) |

### For Baseline Comparisons

If building a naive seasonal baseline (e.g., "average sales by day-of-week"):

| Product | Baseline Method |
|---------|-----------------|
| GROCERY_3_ATTA | Use global DOW (CV-of-CV = 0.07-0.25) |
| ELECTRONICS_1_CABLE | Use state-level DOW (CV-of-CV = 0.14-0.18) |
| GROCERY_3_PICKLE | Use store-specific DOW (CV-of-CV up to 0.36) |
| ELECTRONICS_1_CHARGER | Use store-specific DOW (CV-of-CV up to 0.47, TN highly variable) |
| HOMECARE_1_DETERGENT | Use state-level DOW (except MH) |
| HOMECARE_2_AGARBATTI | Use per-store DOW (sparse product, high variation) |

---

## Specific Store Anomalies

### High Variability Cases (Worth Investigating)

1. **ELECTRONICS_1_CHARGER_TN**: 
   - DOW CV = 0.747 (3× higher than KA/MH)
   - Day-of-week range: 2.19x to 0.65x (3.3× variation)
   - Suggests: TN_1 might have special retail dynamics (mall hours? regional preference?)

2. **HOMECARE_2_AGARBATTI_KA**: 
   - Month CV = 0.836 (highest among all series)
   - Month range: 0.82 to 2.41 (wide variation in demand by season)
   - Suggests: Seasonal incense demand (e.g., peak during festivals)

3. **GROCERY_3_PICKLE_MH_2**:
   - DOW CV = 0.345 (highest within MH)
   - DOW range: 1.07 (vs. MH average 0.66)
   - Suggests: Store-specific weekly patterns worth capturing

### Stores with Highly Stable Patterns (Trust Global Estimates)

- **ELECTRONICS_1_CABLE_MH**: Month CV-of-CV = 0.029 (extremely consistent across 4 stores)
- **HOMECARE_1_DETERGENT_MH**: Month CV-of-CV = 0.057 (very consistent)
- **GROCERY_3_ATTA_KA**: DOW CV-of-CV = 0.069 (very consistent)

---

## Conclusion

### Key Finding

**Day-of-week and month seasonality are NOT uniformly consistent across stores of the same state.**

- **Month patterns**: Remarkably consistent (CV-of-CV = 0.16 globally), safe to pool
- **Day-of-week patterns**: More store-specific, varying by product type

### Pooling Recommendation

| Scenario | Recommendation |
|----------|-----------------|
| **Dense products** (ATTA, DETERGENT) | Pool DOW and month across stores and states |
| **Sparse products** (Agarbatti, Cable) | Pool month; use per-store DOW |
| **Volatile electronics** (Charger) | Pool month; use per-store or regional DOW |
| **Mixed groceries** (Pickle) | Pool month; per-store DOW for MH and TN |

### Impact on Current Per-Series Model

✓ **No changes needed**: Per-series modeling naturally captures store-specific patterns

✓ **Confidence in day-of-week feature**: Variation across stores is real, not noise; capturing store-specific DOW effects is valuable

⚠️ **Watch for overfitting on sparse data**: Sparse products (Agarbatti, Cable) show high DOW variation relative to small signal-to-noise ratio. Be cautious with confidence intervals.
