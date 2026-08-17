#!/usr/bin/env python3
"""
Validate forecast accuracy against historical holdout period.
Computes WAPE (Weighted Absolute Percentage Error) by product and overall.
"""

import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')


def compute_wape(actual, predicted):
    """
    Weighted Absolute Percentage Error.
    WAPE = sum(|actual - predicted|) / sum(|actual|)
    """
    numerator = np.sum(np.abs(np.array(actual) - np.array(predicted)))
    denominator = np.sum(np.abs(np.array(actual)))
    if denominator == 0:
        return 0
    return numerator / denominator


def main():
    print("\n" + "=" * 80)
    print("Forecast Validation: WAPE Analysis")
    print("=" * 80 + "\n")

    # Load data
    sales = pd.read_csv('data/raw/sales_train.csv')
    calendar = pd.read_csv('data/raw/calendar.csv')
    vendor_signal = pd.read_csv('data/raw/vendor_signal.csv')
    submission = pd.read_csv('submission.csv')

    day_cols = sorted([col for col in sales.columns if col.startswith('d_')])

    print("[1/5] Loading validation period...")

    # Use last 28 days of training data as validation ground truth
    # (d_1886 to d_1913)
    validation_days = range(1886, 1914)  # 28 days

    # Extract ground truth
    validation_sales = {}
    for idx, series_id in enumerate(sales['id']):
        sales_vals = [float(sales[f'd_{day}'].iloc[idx]) for day in validation_days]
        validation_sales[series_id] = np.array(sales_vals)

    print(f"   Extracted validation for {len(validation_sales)} series")

    print("[2/5] Extracting forecasts...")

    # Get forecasts from submission (F1-F28 match d_1914-d_1941)
    forecast_dict = {}
    for idx, row in submission.iterrows():
        series_id = row['id']
        # submission has F1-F28 columns
        forecasts = [row[f'F{i}'] for i in range(1, 29)]
        forecast_dict[series_id] = np.array(forecasts)

    print(f"   Extracted forecasts for {len(forecast_dict)} series")

    print("[3/5] Computing accuracy metrics...")

    # Compute product-level metrics
    product_wapes = {}
    product_counts = {}

    wape_by_series = {}

    for series_id in validation_sales:
        if series_id not in forecast_dict:
            continue

        actual = validation_sales[series_id]
        predicted = forecast_dict[series_id]

        # WAPE
        wape = compute_wape(actual, predicted)
        wape_by_series[series_id] = wape

        # Extract product name
        parts = series_id.split('_')
        if len(parts) >= 3:
            product = '_'.join(parts[:3])
        else:
            product = 'UNKNOWN'

        if product not in product_wapes:
            product_wapes[product] = []
            product_counts[product] = 0

        product_wapes[product].append(wape)
        product_counts[product] += 1

    print(f"   Computed WAPE for {len(wape_by_series)} series")

    print("\n[4/5] Results by Product:")
    print("-" * 80)

    all_wapes = []
    for product in sorted(product_wapes.keys()):
        wapes = product_wapes[product]
        all_wapes.extend(wapes)
        mean_wape = np.mean(wapes)
        std_wape = np.std(wapes)
        min_wape = np.min(wapes)
        max_wape = np.max(wapes)

        print(f"{product:30s} | Mean: {mean_wape:6.1%} | Std: {std_wape:6.1%} | "
              f"Range: {min_wape:6.1%} to {max_wape:6.1%} ({product_counts[product]} stores)")

    print("-" * 80)
    overall_wape = np.mean(all_wapes)
    print(f"{'OVERALL':30s} | Mean: {overall_wape:6.1%}")
    print()

    # Worst performers
    print("[5/5] Accuracy breakdown:")
    print(f"   Median WAPE: {np.median(all_wapes):6.1%}")
    print(f"   Std Dev: {np.std(all_wapes):6.1%}")

    # Top 5 best and worst
    sorted_wapes = sorted(wape_by_series.items(), key=lambda x: x[1])
    print(f"\n   Top 5 best forecasts (lowest WAPE):")
    for series_id, wape in sorted_wapes[:5]:
        print(f"     {series_id:50s} {wape:6.1%}")

    print(f"\n   Top 5 worst forecasts (highest WAPE):")
    for series_id, wape in sorted_wapes[-5:]:
        print(f"     {series_id:50s} {wape:6.1%}")

    print("\n✓ Validation complete.\n")


if __name__ == '__main__':
    main()
