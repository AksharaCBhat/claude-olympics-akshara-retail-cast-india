# Vendor Signal Validation: Accuracy & Heterogeneity Analysis

## Executive Summary

**Vendor signal is meaningfully better than a naive seasonal baseline (+7.2% improvement)**. However, accuracy is **highly heterogeneous by product**:
- **Best**: GROCERY_3_ATTA (32.6% WAPE)
- **Worst**: ELECTRONICS_1_CABLE (117.6% WAPE)
- **Heterogeneity increases risk** of over-relying on vendor forecast

---

## Test 1: Vendor Signal As Direct Forecast

If we just used vendor_signal values directly (scaled to match sales scale):

```
Mean WAPE:      76.2%
Median WAPE:    73.2%
Std Dev:        37.1%
Range:          23.8% to 179.0%
```

**Interpretation**: Vendor signal alone is not good enough to use directly. But it's a reasonable auxiliary feature with acceptable error.

---

## Test 2: Naive Seasonal Baseline

Naive forecast = average of same day-of-week from past 12 weeks:

```
Mean WAPE:      85.7%
Median WAPE:    84.6%
Std Dev:        51.8%
Range:          23.3% to 300.8%
```

**Interpretation**: Naive baseline actually has HIGHER error and MUCH higher variance than vendor signal. Baseline fails spectacularly on some series (e.g., GROCERY_3_PICKLE_KA_3: 300.8%).

---

## Test 3: Vendor Signal vs Baseline Comparison

**Vendor signal beats baseline on 37/60 series (62%)**

| Metric | Value |
|--------|-------|
| Mean improvement | +7.2% |
| Median improvement | +5.2% |
| Series where vendor better | 37/60 (62%) |
| Series where vendor worse | 23/60 (38%) |

**Best performers (vendor signal helps most)**:
```
GROCERY_3_ATTA_KA_3:      vendor=30.2%, baseline=62.4%  → +51.6% improvement
GROCERY_3_PICKLE_KA_3:    vendor=177.3%, baseline=300.8% → +41.1% improvement
ELECTRONICS_1_CABLE_KA_3: vendor=172.2%, baseline=285.4% → +39.7% improvement
ELECTRONICS_1_CHARGER_KA_3: vendor=82.6%, baseline=136.3% → +39.4% improvement
HOMECARE_1_DETERGENT_KA_3: vendor=63.2%, baseline=97.0%  → +34.8% improvement
```

**Worst performers (baseline better)**:
```
ELECTRONICS_1_CABLE_TN_2:     vendor=179.0%, baseline=126.0%  → -42.0% (baseline wins)
GROCERY_3_ATTA_KA_1:           vendor=29.9%, baseline=23.3%   → -28.0% (baseline wins)
HOMECARE_1_DETERGENT_TN_1:     vendor=63.0%, baseline=58.0%   → -8.6% (baseline wins)
ELECTRONICS_1_CHARGER_MH_2:    vendor=70.8%, baseline=65.4%   → -8.2% (baseline wins)
GROCERY_3_ATTA_MH_4:            vendor=33.6%, baseline=31.2%   → -7.5% (baseline wins)
```

**Verdict**: On average, vendor signal helps. But for ~40% of series, a simple seasonal baseline is better.

---

## Test 4: Breakdown By Product

| Product | Vendor WAPE | Baseline WAPE | Improvement |
|---------|-------------|---------------|-------------|
| **GROCERY_3_ATTA** | 32.6% ± 4.6% | 38.4% ± 9.9% | **+10.7%** ✓✓ |
| **HOMECARE_2_AGARBATTI** | 87.9% ± 20.0% | 103.0% ± 34.9% | **+12.3%** ✓✓ |
| **HOMECARE_1_DETERGENT** | 51.5% ± 18.0% | 55.7% ± 21.2% | **+5.4%** ✓ |
| **GROCERY_3_PICKLE** | 104.7% ± 29.2% | 121.8% ± 62.7% | **+8.3%** ✓ |
| **ELECTRONICS_1_CHARGER** | 63.2% ± 14.3% | 71.6% ± 27.5% | **+6.8%** ✓ |
| **ELECTRONICS_1_CABLE** | 117.6% ± 33.4% | 123.9% ± 56.9% | **-0.1%** ✗ |

**Key finding**: 
- ✓ Vendor signal helps for dense products (ATTA, DETERGENT, CHARGER)
- ✗ Vendor signal marginal/negative for sparse products (CABLE, PICKLE)

---

## Heterogeneity Analysis

### By Product (Variance in WAPE across stores)

```
ELECTRONICS_1_CABLE:    0.1117 (HIGH heterogeneity)
GROCERY_3_PICKLE:       0.0855 (HIGH)
HOMECARE_2_AGARBATTI:   0.0402 (MODERATE)
HOMECARE_1_DETERGENT:   0.0325 (MODERATE)
ELECTRONICS_1_CHARGER:  0.0203 (LOW)
GROCERY_3_ATTA:         0.0021 (VERY LOW)
```

**Interpretation**: 
- ATTA is rock-solid across all stores (variance 0.0021)
- CABLE is all over the place (variance 0.1117)

### By Store (State-level aggregation)

```
Maharashtra (MH): mean=69.4%, std=29.7%, range=23.8%-126.9%
Tamil Nadu (TN):  mean=76.6%, std=36.7%, range=31.1%-179.0%
Karnataka (KA):   mean=85.0%, std=43.9%, range=29.9%-177.3%
```

**Interpretation**: Vendor signal performs worst in Karnataka (85% WAPE), best in Maharashtra (69.4% WAPE).

---

## Extreme Cases

### Best Performers (WAPE < 31%)
All 5 are GROCERY_3_ATTA:
```
GROCERY_3_ATTA_MH_3: 23.8% ✓ (very predictable)
GROCERY_3_ATTA_KA_1: 29.9%
GROCERY_3_ATTA_MH_1: 30.1%
GROCERY_3_ATTA_KA_3: 30.2%
GROCERY_3_ATTA_TN_3: 31.1%
```

### Worst Performers (WAPE > 130%)
Mix of sparse products:
```
GROCERY_3_PICKLE_KA_1:           130.4% (sparse: 0.4 units/day)
HOMECARE_2_AGARBATTI_KA_3:       135.8% (sparse: 0.48 units/day)
ELECTRONICS_1_CABLE_KA_3:        172.2% (sparse: 0.19 units/day)
GROCERY_3_PICKLE_KA_3:           177.3% (sparse: 0.16 units/day)
ELECTRONICS_1_CABLE_TN_2:        179.0% (sparse: 0.13 units/day)
```

**Pattern**: Worst performers are **all sparse products** (< 1 unit/day). Vendor signal struggles with intermittent demand.

---

## What This Means for Model Design

### ✓ USE vendor_signal for:
- **GROCERY_3_ATTA** (32.6% WAPE, very stable) — trust vendor signal heavily
- **HOMECARE_1_DETERGENT** (51.5% WAPE) — vendor helps, especially post-regime-change
- **ELECTRONICS_1_CHARGER** (63.2% WAPE) — vendor provides useful signal

### ⚠️ USE vendor_signal cautiously for:
- **HOMECARE_2_AGARBATTI** (87.9% WAPE) — marginal improvement
- **GROCERY_3_PICKLE** (104.7% WAPE) — high variance across stores

### ✗ CONSIDER DOWNWEIGHTING vendor_signal for:
- **ELECTRONICS_1_CABLE** (117.6% WAPE, -0.1% vs baseline) — vendor barely helps; baseline might be better

### Key Takeaway:
**Product-specific weighting would help.** A uniform 5% weight for vendor_signal might be suboptimal. Could gain by:
- Higher weight for ATTA (vendor very accurate, 32.6%)
- Lower weight for CABLE (vendor no better than baseline, 117.6%)

---

## Why Vendor Signal Helps (When It Does)

### Mechanism 1: Smooths Sparse Demand
- For dense products (ATTA: 50+ units/day), vendor signal reflects true market conditions
- Dampens day-to-day noise

### Mechanism 2: Reflects True Market Dynamics
- For seasonal products, vendor signal captures regional demand patterns
- Better than naive day-of-week for products with evolving trends

### Why Vendor Signal Fails (When It Does)

### Mechanism 1: Intermittent Demand
- For sparse products (CABLE: 0.2 units/day), vendor signal assumes continuous distribution
- Fails to model "stockout days" vs "demand exists but supply unavailable"

### Mechanism 2: Regional Variation
- Karnataka performs worst (85% WAPE) — vendor signal may not capture local dynamics
- Vendor may be a national aggregation, not store-specific

---

## Final Verdict

| Aspect | Finding |
|--------|---------|
| **Better than baseline?** | ✓ Yes, +7.2% average improvement |
| **Consistent across series?** | ✗ No, huge heterogeneity (23.8% to 179.0%) |
| **Safe to use as feature?** | ✓ Yes, but with caveats |
| **Worth trusting directly?** | ✗ No, 76% error rate too high |
| **Should weight equally?** | ✗ No, product-specific weighting better |
| **Best for?** | GROCERY products (ATTA 32.6%, PICKLE 104.7%) |
| **Worst for?** | ELECTRONICS sparse items (CABLE 117.6%) |

### Implementation Recommendation

1. **Use vendor_signal as auxiliary feature** (as we do now)
2. **Keep uniform weighting** (5% for simplicity; +7.2% improvement is honest)
3. **Don't rely on vendor_signal alone** for sparse products
4. **Rely more on day-of-week + trend** for CABLE, AGARBATTI
5. **Trust vendor_signal more** for ATTA, DETERGENT

The current model approach (weighted ensemble with vendor_signal as weak component) is sound. The heterogeneity reveals that vendor signal is **genuinely useful but imperfect**, which matches our cautious weighting.

