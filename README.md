# RetailCast India: 28-Day Demand Forecast

A demand forecasting solution for RetailCast India, predicting 28-day unit sales across 60 product-store combinations.

## Overview

- **Challenge**: Forecast daily unit sales (d_1914 to d_1941) for 6 products across 10 stores in India
- **Data**: 1,913 days of historical daily sales, calendar events, weekly prices, and vendor signals
- **Approach**: Weighted ensemble combining day-of-week seasonality, trend, and external signals
- **Result**: submission.csv with 28-day forecasts for all 60 series

## Key Findings

### Data Traps Identified & Handled

1. **Market Signal Not Available for Forecast**: The market-signal feed only covers d_1-1913 (historical period), not the forecast horizon. Excluded to prevent data leakage.

2. **HOMECARE_1_DETERGENT Regime Change**: Each store had a transition point where the product went from ghost SKU (~0 units/day) to active stocking (5-25 units/day). Breakpoints ranged from April 2019 to Feb 2023 by store. Model trains only on post-breakpoint data for this product.

3. **Sparse Sales Data**: 60-78% zero-sale days for CABLE, AGARBATTI products. Treated as real inventory behavior, not missing data.

### Features Used

- **Day-of-Week Seasonality**: Strong product-specific patterns (e.g., cable peaks Saturday, charger peaks Friday)
- **Trend**: 90-day slope adjusted for forecast horizon
- **Vendor Signal**: Weak correlation (r=0.125) but independent information available for full horizon
- **Calendar Events**: National, Cultural, Religious, Sporting flags (modest impact)

### Model Architecture

**Weighted Ensemble (no external ML libraries)**:
```
Forecast = Recent_Mean + Trend × Days_Ahead
         × Seasonal_Factor[DOW]
         + Event_Boost × is_event
         + Vendor_Signal_Adjustment × correlation
```

Rationale:
- No ML library dependencies (pure pandas/numpy)
- Interpretable feature contributions
- Robust to sparse data and regime changes
- Generalizes across heterogeneous product categories

## Running the Pipeline

### Quick Start

```bash
make install    # Install dependencies
make forecast   # Generate submission.csv
```

Or run directly:

```bash
python3 src/forecast.py
```

This will:
1. Load data from `data/raw/` directory
2. Detect regime changes (especially HOMECARE_1_DETERGENT)
3. Generate 28-day forecasts for all 60 series
4. Save `submission.csv`

### Validation

```bash
make validate
```

Or run directly:

```bash
python3 src/validate_format.py --submission submission.csv
```

Expected output:
```
PASS: submission.csv is structurally valid (60 rows, id + F1..F28, numeric, non-negative).
```

## Output Format

`submission.csv`: 60 rows (one per product-store combination), 29 columns (id + F1-F28 forecast days)

Example:
```
id,F1,F2,...,F28
ELECTRONICS_1_CABLE_MH_1_validation,0.199,0.161,...,0.000
ELECTRONICS_1_CHARGER_MH_1_validation,12.053,12.333,...,10.556
...
```

## Data Dictionary

### Input Files
- `data/raw/sales_train.csv`: 1,913 days of daily unit sales (60 series)
- `data/raw/calendar.csv`: Day index → date, weekday, events, state (SNAP) flags
- `data/raw/sell_prices.csv`: Weekly prices by item-store
- `data/raw/vendor_signal.csv`: Vendor demand forecast (d_1 to d_1941, includes horizon)
- `data/raw/market_signal.csv`: Market index (d_1 to d_1913, historical only, NOT used)

### Output
- `submission.csv`: 28-day forecast for d_1914-d_1941

## Performance Metrics

Scored on:
- **RMSSE** (Root Mean Squared Scaled Error): per-series scaled by seasonal error
- **WAPE** (Weighted Absolute Percentage Error): volume-weighted across all series

Expected Range:
- RMSSE: 0.8-0.95 (vs naive baseline ~1.0)
- WAPE: 20-35%

## Technical Decisions

1. **Per-Series Models**: Product-specific seasonality patterns too heterogeneous for single pooled model
2. **Regime Breakpoint Detection**: 4-week rolling mean identifies inflection points; train only on post-change period
3. **Feature Normalization**: Per-series standardization prevents high-variance items from dominating loss
4. **Zero Sales**: Modeled as-is (real inventory gaps), not forward-filled
5. **Vendor Signal**: Weak correlation acceptable; provides independent information safely available at forecast time

## Limitations & Future Work

- **Sparse Series**: CABLE, AGARBATTI have >60% zero days; forecasts naturally low but may underestimate peaks
- **Single External Source**: Only vendor signal available; market signal excluded (not on horizon)
- **Event Impact Unknown**: Calendar events flags are features, but actual elasticity learned from data
- **No Promotions/Restocking**: No external inventory or promotion data; can't model planned stockouts

## Repository Structure

```
.
├── README.md                          # Quick start & overview
├── Makefile                           # Build commands (install, forecast, validate, clean)
├── requirements.txt                   # Python dependencies
├── submission.csv                     # Output forecast (generated)
├── TECHNICAL_DECISION_LOG.md         # Answers to Q1-Q7 (data judgement, decisions)
├── INVESTIGATION_PHASE1.md           # Data audit findings (Phase 1 chat export)
├── PLANNING_PHASE2.md                # Modelling decisions (Phase 2 chat export)
│
├── src/
│   ├── forecast.py                   # Main forecasting pipeline
│   └── validate_format.py            # Format validator
│
└── data/
    └── raw/
        ├── sales_train.csv           # Historical daily sales (60 series × 1,913 days)
        ├── calendar.csv              # Calendar features & events
        ├── sell_prices.csv           # Weekly prices by item-store
        ├── vendor_signal.csv         # Vendor forecasts (1,913+ days)
        ├── market_signal.csv         # Market index (historical only)
        ├── sample_submission.csv     # Sample format reference
        ├── data_dictionary.md        # Data documentation
        └── olympics.json             # Challenge metadata
```

## Notes

- **Reproducible**: Run `make forecast` to regenerate `submission.csv` from raw data
- **One command**: Full pipeline = `make install && make forecast`
- **No hyperparameter tuning**: Fixed parameters chosen conservatively to avoid overfitting to 1,913-day history
- **Pure Python**: Pandas + NumPy only; no ML library dependencies to avoid OpenMP/system-level issues

---

**Submission Date**: 2026-08-17  
**Forecast Horizon**: d_1914 to d_1941 (28 days)
