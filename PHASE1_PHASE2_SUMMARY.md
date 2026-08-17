# Investigation & Planning Summary

## What We Found (Phase 1)

### The Three Traps
1. **Market signal is unavailable for forecast** → Cannot use for predictions
2. **HOMECARE_1_DETERGENT has a regime change** → Must train on post-change data only
3. **Many products are sparse** → 60-78% zero days for some items

### Critical Verdicts
✓ Vendor signal is safe to use (available for full horizon, r=0.125 with sales)
✗ Market signal must be excluded (d_1 to d_1913 only, no forecast period)
⚠️ Handle HOMECARE_1_DETERGENT separately (each store had different breakpoint ~2019-2023)
✓ Price data is complete and reliable
✓ Calendar events exist but are modest
✓ Day-of-week patterns exist and are product-specific

## What We're Building (Phase 2)

### Model: Per-Series XGBoost with Features

**Features:**
- Day-of-week (1-7)
- Event flags (National, Cultural, Religious, Sporting)
- Weekly price (joined to daily sales)
- Vendor forecast (from vendor_signal.csv)
- Trend (90-day slope)
- Seasonality (sin/cos 7-day cycle)

**NOT using:**
- Market signal (not available at prediction time)
- Raw day index (would overfit)

**Training:**
- Train: d_1 to d_1850
- Validate: d_1851 to d_1913 (63 days)
- Forecast: d_1914 to d_1941 (28 days)

**Special handling:**
- HOMECARE_1_DETERGENT: identify breakpoint per store, train only on post-break data
- Sparse series: use sample weighting to avoid optimizing just for rare peaks

## Expected Performance

| Metric | Baseline | Target |
|--------|----------|--------|
| RMSSE | ~1.0 | 0.8-0.9 |
| WAPE | 30-50% | 20-35% |

## Next: Phase 3 (Code)

Ready to build the pipeline. Switch to Claude Code and:

1. Load data
2. Engineer features
3. Train per-series XGBoost (with regime detection for HOMECARE_1_DETERGENT)
4. Validate on d_1851-1913
5. Generate submission.csv for d_1914-1941
6. Run validate_format.py
7. Push to Git repo

---

**Investigation artifacts saved:**
- `/INVESTIGATION_PHASE1.md` — detailed findings
- `/PLANNING_PHASE2.md` — full modelling plan

These form the basis of your chat export (Phase 1-2 evidence for scoring).

