# Insights Summary — Product Returns & Refund Analysis

## Executive Validation Highlights
- **Overall Unit Return Rate:** **11.04%** across 10,794 sold units (1,192 valid returned units; $98,544.00 refunded).
- **SQL vs Python Reconciliation:** 100% agreement across all 24 products.
- **5-Product Manual Audit:** **5 / 5** sampled products verified row-by-row with exact match.
- **Orphan Returns Isolated:** **59 orphan return rows** ($6,730.00 unlinked exposure) separated cleanly from product return rates.

## Category Return Performance
| Category    |   SoldQty |   ReturnQty |   GrossRevenue |   RefundAmount |   UnitReturnRatePct |   RefundLeakagePct |
|:------------|----------:|------------:|---------------:|---------------:|--------------------:|-------------------:|
| Footwear    |      2694 |         360 |         228667 |          32887 |               13.36 |              14.38 |
| Apparel     |      2728 |         323 |         165954 |          21474 |               11.84 |              12.94 |
| Electronics |      2719 |         269 |         278453 |          31777 |                9.89 |              11.41 |
| Home Decor  |      2653 |         240 |         122353 |          12406 |                9.05 |              10.14 |

## Top 5 Return Reasons
|   Rank | ReturnReason        |   ReturnEvents |   ReturnedUnits |   RefundAmount |   ShareOfReturnsPct |
|-------:|:--------------------|---------------:|----------------:|---------------:|--------------------:|
|      1 | Size / Fit Issue    |            206 |             334 |          27737 |               28.02 |
|      2 | Defective / Damaged |            168 |             258 |          21566 |               21.64 |
|      3 | Not as Described    |            133 |             209 |          18688 |               17.53 |
|      4 | Changed Mind        |            118 |             198 |          15860 |               16.61 |
|      5 | Wrong Item Sent     |             63 |              90 |           6812 |                7.55 |

## Actionable Recommendations
1. **Fix Top Return Driver (`Size / Fit Issue`):** Accounts for 28.02% of returned units; add interactive size/fit guides and pre-shipment quality checks.
2. **Audit Orphan Returns (`59` rows):** Enforce foreign-key order validation in the returns portal before issuing automated refunds.
