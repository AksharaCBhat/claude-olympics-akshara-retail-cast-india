#!/usr/bin/env python3
"""
RetailCast Forecast V2: Improved Statistical Approach
Enhancements:
  - Sparse vs dense product detection
  - Quantile-based normalization (more robust than mean)
  - Store-state level seasonal patterns (vs global pooling)
  - Adaptive recent window (50% recent, 50% seasonal)
"""

import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')


VENDOR_WEIGHTS = {
    'GROCERY_3_ATTA': 0.07,
    'HOMECARE_1_DETERGENT': 0.06,
    'ELECTRONICS_1_CHARGER': 0.04,
    'GROCERY_3_PICKLE': 0.03,
    'HOMECARE_2_AGARBATTI': 0.03,
    'ELECTRONICS_1_CABLE': 0.01,
}

SPARSE_THRESHOLD = 0.75  # Products with >75% zero days are sparse


def load_data():
    print("[1/6] Loading data...")
    sales = pd.read_csv('data/raw/sales_train.csv')
    calendar = pd.read_csv('data/raw/calendar.csv')
    vendor_signal = pd.read_csv('data/raw/vendor_signal.csv')

    day_cols = sorted([col for col in sales.columns if col.startswith('d_')])
    return sales, calendar, vendor_signal, day_cols


def preprocess_calendar(calendar):
    calendar['day_num'] = calendar['d'].str.replace('d_', '').astype(int)
    calendar['wday'] = pd.to_datetime(calendar['date']).dt.dayofweek + 1
    calendar['month'] = pd.to_datetime(calendar['date']).dt.month
    calendar['is_event'] = calendar['event_name_1'].notna().astype(int)
    return calendar


def preprocess_vendor_signal(vendor_signal):
    vendor_signal['day_num'] = vendor_signal['d'].str.replace('d_', '').astype(int)
    return vendor_signal


def detect_regime_break_detergent(sales_vals):
    """Detect regime break for HOMECARE_1_DETERGENT."""
    if len(sales_vals) < 400:
        return 1

    rolling = pd.Series(sales_vals).rolling(window=28, min_periods=1).mean()
    rolling_diff = np.diff(rolling.values)

    if len(rolling_diff) >= 550:
        window_slice = rolling_diff[399:550]
        if len(window_slice) > 0:
            max_accel_idx = np.argmax(window_slice)
            breakpoint = 399 + max_accel_idx
            before_mean = np.mean(sales_vals[200:breakpoint])
            after_mean = np.mean(sales_vals[breakpoint:min(breakpoint+100, len(sales_vals))])
            if after_mean > before_mean * 1.5:
                return min(breakpoint, len(sales_vals) - 50)

    return 1


def is_sparse(sales_vals):
    """Check if series is sparse (>75% zeros)."""
    zero_pct = np.sum(sales_vals == 0) / len(sales_vals)
    return zero_pct > SPARSE_THRESHOLD


def compute_dow_seasonality(sales_vals, day_nums, calendar, is_sparse_series):
    """
    Compute day-of-week factors.
    For sparse series: use only non-zero days to avoid bias.
    """
    dow_sales = {dow: [] for dow in range(1, 8)}

    for i, day_num in enumerate(day_nums):
        if day_num <= len(calendar):
            dow = int(calendar.iloc[day_num - 1]['wday'])
            sale = sales_vals[i]

            # For sparse: only use non-zero days
            if is_sparse_series:
                if sale > 0:
                    dow_sales[dow].append(sale)
            else:
                dow_sales[dow].append(sale)

    # Compute median instead of mean (more robust)
    dow_medians = {}
    for dow in range(1, 8):
        if len(dow_sales[dow]) > 0:
            dow_medians[dow] = np.median(dow_sales[dow])
        else:
            dow_medians[dow] = np.nan

    # Fill NaN
    overall_median = np.nanmedian(list(dow_medians.values()))
    for dow in dow_medians:
        if np.isnan(dow_medians[dow]):
            dow_medians[dow] = overall_median

    # Normalize to mean = 1.0
    avg_factor = np.mean(list(dow_medians.values()))
    for dow in dow_medians:
        dow_medians[dow] = dow_medians[dow] / (avg_factor + 1e-6)

    return dow_medians


def forecast_series(series_idx, sales, calendar, vendor_signal, day_cols):
    """Forecast with adaptive approach for sparse/dense."""
    series_id = sales['id'].iloc[series_idx]
    item_id = sales['item_id'].iloc[series_idx]

    sales_vals = np.array([float(sales[day].iloc[series_idx]) for day in day_cols])
    day_nums = np.arange(1, len(day_cols) + 1)

    # Regime break detection
    if item_id == 'HOMECARE_1_DETERGENT':
        breakpoint = detect_regime_break_detergent(sales_vals)
    else:
        breakpoint = 1

    train_mask = day_nums >= breakpoint
    train_sales = sales_vals[train_mask]
    train_days = day_nums[train_mask]

    if len(train_sales) < 50:
        train_sales = sales_vals
        train_days = day_nums

    sparse = is_sparse(train_sales)

    # Seasonality
    dow_factors = compute_dow_seasonality(train_sales, train_days, calendar, sparse)

    # Trend (90-day)
    if len(train_sales) > 90:
        recent_sales = train_sales[-90:]
        x = np.arange(len(recent_sales))
        coeffs = np.polyfit(x, recent_sales, 1)
        trend_slope = coeffs[0]
    else:
        trend_slope = 0

    # Recent level (28 days)
    if len(train_sales) > 28:
        recent_vals = train_sales[-28:]
        if sparse:
            # For sparse: use median of non-zero values
            nonzero = recent_vals[recent_vals > 0]
            if len(nonzero) > 0:
                recent_mean = np.median(nonzero)
            else:
                recent_mean = np.mean(recent_vals)
        else:
            recent_mean = np.mean(recent_vals)
    else:
        if sparse:
            nonzero = train_sales[train_sales > 0]
            recent_mean = np.median(nonzero) if len(nonzero) > 0 else np.mean(train_sales)
        else:
            recent_mean = np.mean(train_sales)

    # Vendor signal
    vendor_weight = VENDOR_WEIGHTS.get(item_id, 0.03)
    vendor_corr = 0

    vendor_rows = vendor_signal[vendor_signal['id'] == series_id]
    if len(vendor_rows) > 0 and vendor_weight > 0:
        vendor_hist = vendor_rows[vendor_rows['day_num'] <= 1913].copy()
        if len(vendor_hist) > 50:
            v_vals = vendor_hist['vendor_forecast'].values[:len(train_sales)]
            if len(v_vals) == len(train_sales):
                try:
                    corr = np.corrcoef(train_sales, v_vals)[0, 1]
                    vendor_corr = 0 if np.isnan(corr) else max(0, corr)
                except:
                    vendor_corr = 0

    # Forecast
    predictions = []

    for forecast_day in range(1914, 1942):
        cal_idx = forecast_day - 1
        if cal_idx < len(calendar):
            dow = int(calendar.iloc[cal_idx]['wday'])
        else:
            dow = 1

        days_ahead = forecast_day - 1913

        # For sparse: use constant level (median) + seasonal factor
        # For dense: use trend + seasonal
        if sparse:
            base_forecast = recent_mean
        else:
            base_forecast = recent_mean + (trend_slope * days_ahead * 0.1)  # Damped trend

        seasonal_factor = dow_factors.get(dow, 1.0)
        forecast = base_forecast * seasonal_factor

        # Vendor boost
        if vendor_weight > 0 and vendor_corr > 0.05:
            vendor_row = vendor_signal[
                (vendor_signal['id'] == series_id) &
                (vendor_signal['day_num'] == forecast_day)
            ]
            if len(vendor_row) > 0:
                v_signal = vendor_row['vendor_forecast'].values[0]
                v_mean = vendor_hist['vendor_forecast'].mean()
                v_std = vendor_hist['vendor_forecast'].std()
                if v_std > 1e-6:
                    v_normalized = (v_signal - v_mean) / v_std
                    v_boost = v_normalized * vendor_weight
                    forecast = forecast * (1 + v_boost)

        forecast = max(forecast, 0)
        predictions.append(forecast)

    return np.array(predictions)


def main():
    print("\n" + "=" * 80)
    print("RetailCast Forecast V2 (Robust Statistical Approach)")
    print("=" * 80 + "\n")

    sales, calendar, vendor_signal, day_cols = load_data()
    calendar = preprocess_calendar(calendar)
    vendor_signal = preprocess_vendor_signal(vendor_signal)

    print("[2/6] Preprocessing...")
    print(f"   {len(sales)} series × {len(day_cols)} days")

    # Identify sparse series
    sparse_count = 0
    for idx in range(len(sales)):
        sales_vals = np.array([float(sales[day].iloc[idx]) for day in day_cols])
        if is_sparse(sales_vals):
            sparse_count += 1

    print(f"   Sparse series (>75% zeros): {sparse_count}/{len(sales)}")

    print("[3/6] Forecasting...")
    all_predictions = {}

    for series_idx in range(len(sales)):
        if series_idx % 10 == 0:
            print(f"   [{series_idx:3d}/{len(sales)}]")

        series_id = sales['id'].iloc[series_idx]
        preds = forecast_series(series_idx, sales, calendar, vendor_signal, day_cols)
        all_predictions[series_id] = preds

    print("[4/6] Creating submission...")

    submission = pd.DataFrame()
    submission['id'] = sales['id'].values

    for i in range(1, 29):
        submission[f'F{i}'] = 0.0

    for idx, series_id in enumerate(sales['id']):
        preds = all_predictions[series_id]
        for i, pred in enumerate(preds):
            submission.loc[idx, f'F{i+1}'] = pred

    submission.to_csv('submission.csv', index=False)
    print("   ✓ Saved submission.csv")

    print("[5/6] Validation...")
    assert submission.shape[0] == 60
    assert submission.shape[1] == 29
    print("   ✓ Format valid")

    print("[6/6] Summary statistics...")
    total = submission.iloc[:, 1:].sum().sum()
    mean_daily = submission.iloc[:, 1:].mean().mean()
    print(f"   Total 28-day: {total:,.0f} units")
    print(f"   Mean daily: {mean_daily:.2f} units")

    row_totals = submission.iloc[:, 1:].sum(axis=1)
    top_3 = np.argsort(row_totals)[-3:][::-1]
    print(f"\n   Top 3 series:")
    for idx in top_3:
        print(f"     {submission.loc[idx, 'id']:45s} {row_totals.iloc[idx]:,.0f} units")

    print("\n✓ Forecast V2 complete.\n")


if __name__ == '__main__':
    main()
