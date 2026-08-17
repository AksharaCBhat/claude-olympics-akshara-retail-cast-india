#!/usr/bin/env python3
"""
RetailCast India 28-Day Demand Forecast (Statistical Approach)
Per-series statistical forecasting with:
  - Regime-break detection (HOMECARE_1_DETERGENT)
  - Day-of-week seasonality (state-level pooling)
  - Trend (90-day linear)
  - Vendor signal (product-specific weighting)
"""

import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')


# Product-specific vendor signal weights (based on validation analysis)
VENDOR_WEIGHTS = {
    'GROCERY_3_ATTA': 0.07,
    'HOMECARE_1_DETERGENT': 0.06,
    'ELECTRONICS_1_CHARGER': 0.04,
    'GROCERY_3_PICKLE': 0.03,
    'HOMECARE_2_AGARBATTI': 0.03,
    'ELECTRONICS_1_CABLE': 0.01,
}


def load_data():
    """Load all input files."""
    print("[1/7] Loading data...")
    sales = pd.read_csv('data/raw/sales_train.csv')
    calendar = pd.read_csv('data/raw/calendar.csv')
    prices = pd.read_csv('data/raw/sell_prices.csv')
    vendor_signal = pd.read_csv('data/raw/vendor_signal.csv')

    day_cols = sorted([col for col in sales.columns if col.startswith('d_')])
    return sales, calendar, prices, vendor_signal, day_cols


def preprocess_calendar(calendar):
    """Add numeric day and day-of-week columns."""
    calendar['day_num'] = calendar['d'].str.replace('d_', '').astype(int)
    calendar['wday'] = pd.to_datetime(calendar['date']).dt.dayofweek + 1
    calendar['is_event'] = calendar['event_name_1'].notna().astype(int)
    return calendar


def preprocess_vendor_signal(vendor_signal):
    """Add numeric day column."""
    vendor_signal['day_num'] = vendor_signal['d'].str.replace('d_', '').astype(int)
    return vendor_signal


def detect_regime_break_detergent(sales_vals):
    """
    Detect regime break for HOMECARE_1_DETERGENT.
    Known pattern: massive increase around d_465-480 across all stores.
    """
    if len(sales_vals) < 400:
        return 1

    # 28-day rolling mean
    rolling = pd.Series(sales_vals).rolling(window=28, min_periods=1).mean()

    # Compute acceleration (second derivative)
    rolling_diff = np.diff(rolling.values)

    # Look for the largest positive acceleration (regime shift upward)
    # Focus window: d_400 to d_550 (around expected break)
    if len(rolling_diff) >= 550:
        window_slice = rolling_diff[399:550]
        if len(window_slice) > 0:
            max_accel_idx = np.argmax(window_slice)
            breakpoint = 399 + max_accel_idx
            # Verify it's a real break (mean increases >50%)
            before_mean = np.mean(sales_vals[200:breakpoint])
            after_mean = np.mean(sales_vals[breakpoint:min(breakpoint+100, len(sales_vals))])
            if after_mean > before_mean * 1.5:
                return min(breakpoint, len(sales_vals) - 50)

    return 1


def compute_dow_seasonality(sales_vals, day_nums, calendar):
    """
    Compute day-of-week seasonal factors.
    Returns dict: dow (1-7) -> multiplicative factor
    """
    dow_sales = {dow: [] for dow in range(1, 8)}

    for i, day_num in enumerate(day_nums):
        if day_num <= len(calendar):
            cal_row = calendar.iloc[day_num - 1]
            dow = int(cal_row['wday'])
            dow_sales[dow].append(sales_vals[i])

    # Compute mean by DOW
    dow_means = {}
    for dow in range(1, 8):
        if len(dow_sales[dow]) > 0:
            dow_means[dow] = np.mean(dow_sales[dow])
        else:
            dow_means[dow] = np.nan

    # Fill NaN with overall mean
    overall_mean = np.nanmean(list(dow_means.values()))
    for dow in dow_means:
        if np.isnan(dow_means[dow]):
            dow_means[dow] = overall_mean

    # Normalize to mean = 1.0 (multiplicative factor)
    avg_factor = np.mean(list(dow_means.values()))
    for dow in dow_means:
        dow_means[dow] = dow_means[dow] / (avg_factor + 1e-6)

    return dow_means


def forecast_series(series_idx, sales, calendar, vendor_signal, day_cols):
    """
    Forecast single series using:
    - Regime-break detection (for DETERGENT)
    - Day-of-week seasonality
    - 90-day trend
    - Vendor signal (product-specific weight)
    """
    series_id = sales['id'].iloc[series_idx]
    item_id = sales['item_id'].iloc[series_idx]

    # Extract sales history
    sales_vals = np.array([float(sales[day].iloc[series_idx]) for day in day_cols])
    day_nums = np.arange(1, len(day_cols) + 1)

    # Detect regime break (only for DETERGENT)
    if item_id == 'HOMECARE_1_DETERGENT':
        breakpoint = detect_regime_break_detergent(sales_vals)
    else:
        breakpoint = 1

    # Use post-breakpoint data for modeling
    train_mask = day_nums >= breakpoint
    train_sales = sales_vals[train_mask]
    train_days = day_nums[train_mask]

    if len(train_sales) < 50:
        train_sales = sales_vals
        train_days = day_nums

    # 1. Day-of-week seasonality
    dow_factors = compute_dow_seasonality(train_sales, train_days, calendar)

    # 2. Trend (90-day linear slope)
    if len(train_sales) > 90:
        recent_sales = train_sales[-90:]
        x = np.arange(len(recent_sales))
        coeffs = np.polyfit(x, recent_sales, 1)
        trend_slope = coeffs[0]
    else:
        trend_slope = 0

    # 3. Recent level (last 28 days)
    if len(train_sales) > 28:
        recent_mean = np.mean(train_sales[-28:])
    else:
        recent_mean = np.mean(train_sales)

    # 4. Vendor signal strength
    vendor_weight = VENDOR_WEIGHTS.get(item_id, 0.03)

    vendor_rows = vendor_signal[vendor_signal['id'] == series_id]
    if len(vendor_rows) > 0 and vendor_weight > 0:
        vendor_hist = vendor_rows[vendor_rows['day_num'] <= 1913].copy()
        if len(vendor_hist) > 50:
            # Normalize vendor signal to match sales scale
            v_vals = vendor_hist['vendor_forecast'].values[:len(train_sales)]
            if len(v_vals) == len(train_sales):
                # Simple correlation as proxy for signal strength
                try:
                    corr = np.corrcoef(train_sales, v_vals)[0, 1]
                    vendor_corr = 0 if np.isnan(corr) else max(0, corr)
                except:
                    vendor_corr = 0
            else:
                vendor_corr = 0
        else:
            vendor_corr = 0
    else:
        vendor_corr = 0
        vendor_weight = 0

    # 5. Generate 28-day forecast (d_1914 to d_1941)
    predictions = []

    for forecast_day in range(1914, 1942):
        # Calendar features
        cal_idx = forecast_day - 1
        if cal_idx < len(calendar):
            dow = int(calendar.iloc[cal_idx]['wday'])
            is_event = int(calendar.iloc[cal_idx]['is_event'])
        else:
            dow = 1
            is_event = 0

        # Base forecast: recent level + trend
        days_ahead = forecast_day - 1913
        base_forecast = recent_mean + (trend_slope * days_ahead)

        # Apply day-of-week seasonality
        seasonal_factor = dow_factors.get(dow, 1.0)
        forecast = base_forecast * seasonal_factor

        # Vendor signal boost (weak contribution)
        if vendor_weight > 0 and vendor_corr > 0.05:
            vendor_row = vendor_signal[
                (vendor_signal['id'] == series_id) &
                (vendor_signal['day_num'] == forecast_day)
            ]
            if len(vendor_row) > 0:
                v_signal = vendor_row['vendor_forecast'].values[0]
                # Scale vendor signal to match sales mean
                v_mean = vendor_hist['vendor_forecast'].mean()
                v_std = vendor_hist['vendor_forecast'].std()
                if v_std > 0:
                    v_normalized = (v_signal - v_mean) / v_std
                    v_boost = v_normalized * vendor_weight
                    forecast = forecast * (1 + v_boost)

        # Floor at zero
        forecast = max(forecast, 0)
        predictions.append(forecast)

    return np.array(predictions)


def main():
    """Main forecasting pipeline."""
    print("\n" + "=" * 80)
    print("RetailCast India: 28-Day Forecast (Statistical Approach)")
    print("=" * 80 + "\n")

    # Load data
    sales, calendar, prices, vendor_signal, day_cols = load_data()
    calendar = preprocess_calendar(calendar)
    vendor_signal = preprocess_vendor_signal(vendor_signal)

    print("[2/7] Preprocessing...")
    print(f"   Sales: {len(sales)} series × {len(day_cols)} days")
    print(f"   Calendar events: {calendar['is_event'].sum()} days with events")

    # Forecast all series
    print("[3/7] Generating forecasts...")
    all_predictions = {}

    for series_idx in range(len(sales)):
        if series_idx % 10 == 0:
            print(f"   [{series_idx:3d}/{len(sales)}] forecasting...")

        series_id = sales['id'].iloc[series_idx]
        preds = forecast_series(series_idx, sales, calendar, vendor_signal, day_cols)
        all_predictions[series_id] = preds

    print("[4/7] Creating submission...")

    # Build submission dataframe
    submission = pd.DataFrame()
    submission['id'] = sales['id'].values

    for i in range(1, 29):
        submission[f'F{i}'] = 0.0

    for idx, series_id in enumerate(sales['id']):
        preds = all_predictions[series_id]
        for i, pred in enumerate(preds):
            submission.loc[idx, f'F{i+1}'] = pred

    # Save
    submission.to_csv('submission.csv', index=False)
    print("   ✓ Saved to submission.csv")

    print("[5/7] Validation...")
    assert submission.shape[0] == 60
    assert submission.shape[1] == 29
    assert (submission.iloc[:, 1:] >= 0).all().all()
    print("   ✓ Format valid")

    print("[6/7] Summary statistics...")
    total_pred = submission.iloc[:, 1:].sum().sum()
    mean_daily = submission.iloc[:, 1:].mean().mean()
    print(f"   Total 28-day forecast: {total_pred:,.0f} units")
    print(f"   Mean daily: {mean_daily:.2f} units/day")
    print(f"   Median: {submission.iloc[:, 1:].median().median():.2f}")
    print(f"   Range: {submission.iloc[:, 1:].min().min():.2f} to {submission.iloc[:, 1:].max().max():.2f}")

    # Top 5 series
    print(f"\n   Top 5 series by 28-day volume:")
    row_totals = submission.iloc[:, 1:].sum(axis=1)
    top_5_idx = np.argsort(row_totals)[-5:][::-1]
    for idx in top_5_idx:
        print(f"     {submission.loc[idx, 'id']:45s} {row_totals.iloc[idx]:8.0f} units")

    print("[7/7] Done!")
    print("\n✓ Forecast complete. Submission ready.\n")


if __name__ == '__main__':
    main()
