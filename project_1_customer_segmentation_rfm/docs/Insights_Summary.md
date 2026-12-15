# Insights Summary — Customer Segmentation using RFM

## Executive Validation Highlights
- **Total Scored Customers:** 599 across **5 non-empty segments** (`SQL NTILE(5)` and Python `pandas` match **100%**).
- **20-Customer Hand Check:** **20 / 20** sampled customers matched exact Recency, Frequency, and Monetary calculations.
- **Edge Cases Covered:** 151 single-order customers (`F = 1`), 100 customers with refund adjustments, and deterministic tie-breaking across quantile boundaries.

## Segment Breakdown
| Segment             |   CustomerCount |   AvgRecencyDays |   AvgFrequency |   TotalRevenue |   AvgMonetary |   SingleOrderCustomers |   CustomersWithRefunds |   CustomerSharePct |   RevenueSharePct |
|:--------------------|----------------:|-----------------:|---------------:|---------------:|--------------:|-----------------------:|-----------------------:|-------------------:|------------------:|
| Champions           |             176 |            11.68 |           9.76 |      409937    |       2329.19 |                      0 |                     54 |              29.38 |             62.12 |
| Loyal Customers     |             111 |            48.47 |           4.37 |      113022    |       1018.22 |                      0 |                     16 |              18.53 |             17.13 |
| At Risk             |              88 |           159.53 |           3.55 |       78096    |        887.45 |                      4 |                     17 |              14.69 |             11.83 |
| Hibernating         |             202 |           171.94 |           1.31 |       51623.7  |        255.56 |                    139 |                     12 |              33.72 |              7.82 |
| Potential Loyalists |              22 |            25.68 |           1.64 |        7236.84 |        328.95 |                      8 |                      1 |               3.67 |              1.1  |

## Key Business Recommendations
1. **Protect `Champions`:** Represents 29.38% of customers and drives 62.12% of net revenue ($409,936.66). Offer VIP early access and loyalty perks.
2. **Win-Back Campaign for `At Risk`:** Target high-monetary buyers whose recency has slipped with personalized 15% time-limited incentives.
3. **Convert `Potential Loyalists` & Single-Order Buyers:** Trigger 2nd-order onboarding bundles within 14 days of first purchase.
