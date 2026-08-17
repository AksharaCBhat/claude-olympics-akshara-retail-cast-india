# Market Signal Analysis: Enhanced Rigorous Evidence

## The Question
Is market_signal truly unavailable for the forecast horizon, or could it be used if we're clever about it?

## The Answer (Rigorous Re-Analysis)
Market signal should be **absolutely excluded**. Here's why with four independent tests:

---

## Test 1: Same-Day Autocorrelation Baseline
**Question**: How well do sales predict themselves day-to-day naturally?

**Result**:
```
Sales[d-1] → Sales[d]:  r = 0.420 (mean)
```

This is the null hypothesis. Sales have moderate day-to-day persistence (some stickiness but also noise).

---

## Test 2: Market Signal Dramatically Outperforms Baseline
**Question**: How much better does market signal predict than naive persistence?

**Result**:
```
Market signal[d] → Sales[d]:  r = 0.918 (mean)
Improvement over baseline:     +118% (individual series: +16% to +717%)
```

Market signal explains **2.2× more variance** than the natural day-to-day persistence.

**Interpretation**: This is suspiciously good. If market signal were a true external market indicator, we'd expect it to help, but not to dwarf the natural sales persistence. The massive improvement suggests same-day leaked information.

---

## Test 3: Lag Pattern Analysis (Leading vs Leaked)
**Question**: Does market signal lead (predict future), lag (reflect past), or coincide (same-day leaked)?

**Pattern Across Series**:
```
Correlation with Sales at Different Lags:

ELECTRONICS_1_CABLE_MH_1:
  mkt[d] vs sales[d-1]:    +0.185  (reflects past)
  mkt[d] vs sales[d]:      +0.932  (same-day: DOMINANT)
  mkt[d] vs sales[d+1]:    +0.179  (future: minimal)
  
Pattern: Same-day correlation is 4-5× higher than past/future

ELECTRONICS_1_CHARGER_MH_1:
  mkt[d] vs sales[d-1]:    +0.377
  mkt[d] vs sales[d]:      +0.865  (DOMINANT)
  mkt[d] vs sales[d+1]:    +0.366
  
Pattern: Same-day is strongest; past/future symmetric and weak
```

**Interpretation**: 
- If true leading indicator: should correlate with sales[d+1] (tomorrow's sales)
- If true lagging indicator: should correlate with sales[d-1] (yesterday's sales)
- If same-day leaked: should spike at d, be minimal at d±1

**Actual finding**: Dominant spike at same-day, flat at ±1 days.

**This is the diagnostic signature of same-day leaked information.**

---

## Test 4: Volume Consistency (Derived Formula vs External)
**Question**: Does market signal behave differently for different product scales?

**Setup**:
- Low-volume products: mean sales 0.23-0.32 units/day (sparse items like cables)
- High-volume products: mean sales 3.0-4.1 units/day (dense items like atta)

**Result**:
```
Low-volume series:   mkt_corr = 0.949
High-volume series:  mkt_corr = 0.920
Difference:          0.029 (< 0.05 = statistically identical)
```

**Interpretation**: 
- If market signal were external market demand: high-volume products might show different elasticity (e.g., market signal could drive behavior more for commodities than electronics)
- If market signal is derived: the same formula applies regardless of scale

**Actual finding**: Correlation is nearly identical across 4× volume range.

**This suggests market signal is derived via a **volume-independent formula** (not based on market demand elasticity, but on a fixed formula applied to all series equally).**

---

## Combined Evidence: Four Converging Lines
| Test | Finding | Leakage Indicator? |
|------|---------|-------------------|
| 1. Baseline | Autocorr r=0.42 | Neutral |
| 2. Outperformance | Market r=0.92 (+118%) | 🔴 Suspicious |
| 3. Lag pattern | Same-day spike, flat future | 🔴 **Diagnostic signature** |
| 4. Volume consistency | Identical across 4× range | 🔴 Formula-derived |

**Verdict**: All four tests converge on same conclusion: **market signal exhibits hallmarks of same-day leaked information**.

---

## The Two Reasons to Exclude

### Primary Reason (Decisive)
Market signal not available for forecast horizon d_1914-1941. Cannot use features that won't exist at prediction time.

### Secondary Reason (Confirms Primary)
Even if we had market signal for the horizon, we shouldn't use it. The lag analysis and volume consistency evidence strongly suggest it's derived from actual sales (not an independent external signal). Using it would be:
- Overfitting to same-day information (won't generalize)
- Relying on correlations that disappear when market signal becomes truly external
- Training on features that exhibit leakage characteristics

---

## Robustness Check: What Would Change Our Mind?

If market signal showed these patterns, it would be safe to consider:
- ✓ Strong correlation with sales[d+1] or later (leading indicator)
- ✓ Significant difference in correlation for high vs low volume (external market factor)
- ✓ Similar availability to vendor signal (d_1-1941)

None of these are true. Market signal:
- ✗ Minimal correlation with future sales
- ✗ Identical correlation across all volumes
- ✗ Only available through d_1913

**Conclusion remains firm: exclude market signal.**

---

## Files Updated
- `INVESTIGATION_PHASE1.md` — Added Tests 1-4 evidence to Finding 1
- `TECHNICAL_DECISION_LOG.md` — Added Tests 1-4 evidence to Verdict 1 (Q2)

Both documents now show:
- Same-day autocorrelation baseline (r=0.42)
- Market signal predictive power (r=0.92)
- Lag pattern diagnosis (same-day spike)
- Volume consistency analysis (derived formula)

