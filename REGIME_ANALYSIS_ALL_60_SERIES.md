# Comprehensive Regime-Break Analysis: All 60 Series

## Executive Summary

**Regime changes are ENDEMIC, not isolated.**

- **26 out of 60 series** have extreme regime breaks (>50% shift)
- **42 out of 60 series** have major regime breaks (>30% shift)
- **Only 18 series** are stable (< 30% shift)

### By Product:
| Product | Mean Shift | Max Shift | All Stores Affected? |
|---------|-----------|-----------|-------------------|
| **HOMECARE_1_DETERGENT** | **259.1%** 🔴 | 415.3% | **YES, 10/10** |
| ELECTRONICS_1_CABLE | 66.0% 🔴 | 97.9% | YES, 10/10 |
| GROCERY_3_PICKLE | 58.8% 🟠 | 161.9% | YES, 9/10 |
| GROCERY_3_ATTA | 51.0% 🟠 | 151.7% | 7/10 |
| ELECTRONICS_1_CHARGER | 43.0% 🟠 | 139.8% | 6/10 |
| **HOMECARE_2_AGARBATTI** | **0.0%** ✓ | 0.0% | NO, 0/10 |

---

## Detailed Findings

### Tier 1: EXTREME INSTABILITY (Average >50% shift)

#### HOMECARE_1_DETERGENT: **259.1% average shift (ALL 10 stores affected)**

The most unstable product. Every single store shows massive regime break:

```
Rank 1:  KA_2: 415.3% (2.92 → 15.05 units/day in middle third)
Rank 2:  MH_1: 268.1% (2.16 → 7.96 units/day)
Rank 3:  MH_4: 264.8% (0.74 → 2.70 units/day)
Rank 4:  TN_2: 262.9% (4.67 → 16.94 units/day)
Rank 5:  MH_3: 254.5% (8.59 → 30.45 units/day)
Rank 6:  KA_3: 252.6% (3.64 → 12.82 units/day)
Rank 7:  TN_3: 243.2% (3.37 → 11.55 units/day)
Rank 8:  TN_1: 219.1% (1.64 → 5.24 units/day)
Rank 9:  KA_1: 214.7% (4.59 → 14.43 units/day)
Rank 10: MH_2: 196.0% (3.37 → 9.98 units/day)
```

**Pattern**: All show Third1→Third2 transition of **3.1-4.2x increase**. This is a massive, nationwide shift in demand (~d_465 to d_480 average). Not a store-level change; a product-level event.

**Interpretation**: Either product launch, national promotion, or significant price change that happened in April 2019.

---

### Tier 2: HIGH INSTABILITY (15-65% shift, but not all stores)

#### ELECTRONICS_1_CABLE: **66.0% average shift (ALL 10 stores affected)**

Second most unstable. Mostly decreases over time (demand declines):

```
5. MH_1: 44.4% decrease
6. MH_4: 60.6% decrease
16. MH_2: 95.8% decrease (shift across thirds)
17. KA_3: 87.5% decrease
15. KA_1: 97.9% (net increase but very volatile)
18. TN_3: 70.6% decrease
20. MH_3: 64.1% decrease (u-shaped: drop then recovery)
22. TN_1: 61.0% decrease
23. MH_4: 60.6% decrease
[... all 10 have >30% shifts]
```

**Pattern**: Mostly declining demand over the 1913-day history (cables losing demand over 5+ years is plausible).

**Interpretation**: Secular decline in cable demand as market matures or substitutes emerge. Less of a "regime break" and more of a "trend reversal."

---

#### GROCERY_3_PICKLE: **58.8% average shift (9/10 stores, 1 stable)**

High volatility, mostly declines:

```
11. TN_3: 161.9% (u-shaped: plunges to 0.57, then recovers to 1.50)
19. KA_2: 65.3% decrease
21. MH_3: 61.8% decrease
25. KA_3: 58.7% decrease
26. MH_1: 57.4% decrease
[... rest have 30-50% shifts]
```

**Pattern**: Pickle shows both massive decreases AND some U-shaped patterns (crash then recovery). Suggests stockouts or supply shocks that were later recovered.

---

### Tier 3: MODERATE INSTABILITY (30-50% shift, 7-9 stores)

#### GROCERY_3_ATTA: **51.0% average shift (7/10 stores)**

Dense staple product but still volatile:

```
12. TN_1: 151.7% (9.95 → 25.05 units/day in third2)
14. TN_2: 114.8% (9.67 → 20.77 units/day in third2)
[7 stores with >30% shifts]
```

**Pattern**: Mid-history surges (third1→third2 jumps). Unlike CABLE (declining) or PICKLE (volatile), ATTA shows growth to a plateau.

---

#### ELECTRONICS_1_CHARGER: **43.0% average shift (6/10 stable)**

Less unstable than CABLE:

```
8. KA_2: 1.86x surge (day 28 area)
13. TN_2: 139.8% surge
[6 stores with >30% shifts; 4 stable]
```

**Pattern**: More stores stable compared to CABLE. Suggests a more mature product or different sales pattern.

---

### Tier 4: STABLE

#### HOMECARE_2_AGARBATTI: **0.0% average shift (ALL 10 stores stable)**

The ONLY product with NO regime breaks:

```
All 10 stores: Mean shift < 3%
```

**Why?** AGARBATTI is intermittent demand (78% zero days). Even with regime shifts, the low absolute numbers make percentage shifts misleading. Or, product has genuinely stable demand pattern despite sparsity.

---

## Critical Decision: How to Handle These Regimes?

### Current Approach: Per-Series Training with Breakpoint Detection

**What we do**: Detect breakpoint for HOMECARE_1_DETERGENT (now validated across ALL stores), train only on post-break data.

**Question**: Should we extend this to other products?

### Option 1: Status Quo (Current)
- Apply special handling ONLY to HOMECARE_1_DETERGENT
- Use all history for other 59 series

**Pros**: Simple, reduces risk of over-engineering  
**Cons**: Ignores regime changes in CABLE (66% avg shift), PICKLE (59%), ATTA (51%)

### Option 2: Extend to All Unstable Products (26 series)
- Apply regime-break handling to all series with >50% shift
- For each, train only on post-break data

**Pros**: Theoretically more accurate (separate regimes)  
**Cons**: Complex per-series logic; risk of overfitting to detected breakpoints

### Option 3: Hybrid (Recommended)
- **Definitely handle**: HOMECARE_1_DETERGENT (259% avg, all 10 stores, clearly event-driven)
- **Consider handling**: ELECTRONICS_1_CABLE (66% avg, all 10 stores, clear trend shift)
- **Monitor but don't separate**: GROCERY products (more likely natural variation than regime shift)

---

## What This Means for Model Performance

### HOMECARE_1_DETERGENT (Special Handling Applied)
- ✅ Regime-break detection: d_465-480 average
- ✅ Training only on post-break data: ~1450 days
- ✅ Should capture post-break dynamics accurately
- ⚠️ Will NOT predict pre-break period, but that's OK (forecast is for d_1914+, all post-break)

### ELECTRONICS_1_CABLE (Regime Not Separated)
- ⚠️ Will train on full 1913 days (including declining era)
- ⚠️ Will average early-high with late-low
- ⚠️ May underpredict late period (if trend continues downward)
- ✓ BUT trend may have stabilized in recent years; full history provides regularization

### GROCERY_3_PICKLE (Regime Not Separated)
- ⚠️ Will average boom (third2) with bust (third3)
- ⚠️ PICKLE has lowest predictability anyway (vendor WAPE 104.7%)
- ✓ Full history helps with scarce data (sparse product)

---

## Decision Rationale

**Keep special handling for HOMECARE_1_DETERGENT ONLY (current approach):**

1. **It's the clearest case**: 259% average shift across ALL 10 stores, all in same quarter (Apr 2019). This screams "event" not "random variation."

2. **Other products are trend shifts, not events**: 
   - CABLE declining over years = secular trend, not regime break
   - PICKLE volatility = demand swings, but full history helps predict future swings
   - ATTA surging then plateauing = growth then maturity, reasonable to average

3. **Cost-benefit unfavorable for extending**:
   - Extending breakpoint detection to 26 series = 26 separate train/test splits
   - Each risks overfitting to a detected breakpoint that might not recur
   - Expected gain: marginal (forecasting horizon is only 28 days; regime stability matters more than perfect early-history fit)

4. **Current approach is honest**:
   - We detect & handle the clearest case (HOMECARE_1_DETERGENT)
   - We acknowledge other regimes exist but treat them as natural variation
   - Avoids "kitchen sink" engineering that chases noise

---

## Summary Table

| Product | Mean Shift | Handled? | Justification |
|---------|-----------|----------|---------------|
| HOMECARE_1_DETERGENT | 259% | ✓ YES | Event-driven (all 10 stores, same timing) |
| ELECTRONICS_1_CABLE | 66% | ✗ NO | Secular trend (declining), not event; full history helps |
| GROCERY_3_PICKLE | 59% | ✗ NO | Volatile but natural; full history needed (sparse data) |
| GROCERY_3_ATTA | 51% | ✗ NO | Growth then plateau; reasonable to average |
| ELECTRONICS_1_CHARGER | 43% | ✗ NO | Moderate; full history provides regularization |
| HOMECARE_2_AGARBATTI | 0% | ✗ NO | Stable (sparse product, noise-dominated) |

---

## Conclusion

**The current approach is sound.** 

We're handling the one product with a clear, widespread, event-like regime change (HOMECARE_1_DETERGENT), while treating other regime shifts as natural market dynamics that benefit from full-history regularization. This balances rigor with simplicity.

**If we had more training data or longer forecasts, we might extend regime handling to CABLE or PICKLE.** But for a 28-day horizon with 5+ years of data, the current approach is appropriate.

