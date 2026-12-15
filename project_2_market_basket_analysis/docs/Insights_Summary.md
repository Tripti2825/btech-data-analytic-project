# Insights Summary — Market Basket Analysis

## Executive Validation Highlights
- **Total Valid Baskets ($N$):** 2,087 (`449` single-item baskets; `1638` multi-item baskets).
- **SQL vs Python Pair Count Parity:** **320 distinct item pairs** checked across SQL self-joins and Python combinations — **100% exact count agreement (0 mismatches)**.
- **Rare Item Guardrail:** 4 rare specialty SKUs (`< 15` baskets: Kombucha Reserve, Matcha Ceremonial, Saffron Tin, Truffle Oil) isolated so spurious low-count pairs do not skew Lift rankings.

## Top 10 Item Pairs (Support, Confidence & Lift)
|   Rank | PairLabel                         |   Python_PairCount |   SQL_PairCount |   Support |   Confidence_A_to_B |   Confidence_B_to_A |   Lift |
|-------:|:----------------------------------|-------------------:|----------------:|----------:|--------------------:|--------------------:|-------:|
|      1 | Tortilla Chips + Salsa Dip        |                100 |             100 |    0.0479 |              0.3846 |              0.3704 | 2.9729 |
|      2 | Arabica Coffee + Oat Milk 1L      |                 80 |              80 |    0.0383 |              0.3404 |              0.3306 | 2.9358 |
|      3 | Pasta Penne + Marinara Sauce      |                 83 |              83 |    0.0398 |              0.3281 |              0.3168 | 2.6132 |
|      4 | Artisan Bread + Organic Butter    |                 73 |              73 |    0.035  |              0.2694 |              0.3188 | 2.4549 |
|      5 | Greek Yogurt + Raw Honey          |                 71 |              71 |    0.034  |              0.2983 |              0.2679 | 2.3494 |
|      6 | Arabica Coffee + Dark Chocolate   |                 61 |              61 |    0.0292 |              0.2596 |              0.2552 | 2.2667 |
|      7 | Rolled Oats + Organic Bananas     |                 81 |              81 |    0.0388 |              0.2924 |              0.2978 | 2.2437 |
|      8 | Marinara Sauce + Olive Oil 500ml  |                 65 |              65 |    0.0311 |              0.2481 |              0.2754 | 2.1939 |
|      9 | Rolled Oats + Raw Honey           |                 74 |              74 |    0.0355 |              0.2671 |              0.2792 | 2.1039 |
|     10 | Artisan Bread + Avocado Twin Pack |                 56 |              56 |    0.0268 |              0.2066 |              0.2445 | 1.8832 |

## Merchandising Recommendations
1. **Checkout Cross-Sell Popups:** Bundle top-lift pairs (such as `Tortilla Chips + Salsa Dip` with Lift `2.9729`) directly in cart recommendations.
2. **Aisle & Combo Pricing:** Place complementary Pantry & Bakery pairs adjacent to each other and launch "Buy Together & Save 10%" promotions.
