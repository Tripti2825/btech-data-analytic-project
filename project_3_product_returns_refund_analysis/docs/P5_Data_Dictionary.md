# P5: Data Dictionary — Product Returns & Refund Analysis

## Sample `orders_raw.csv` (First 5 Rows)

| OrderLineID   | OrderID   | CustomerID   | OrderDate   | ProductID   | ProductName         | Category    |   SoldQty |   UnitPrice |
|:--------------|:----------|:-------------|:------------|:------------|:--------------------|:------------|----------:|------------:|
| OL00803       | ORD70400  | CUST5566     | 2025-07-01  | SKU311      | Comfort Sandals     | Footwear    |         3 |          34 |
| OL02180       | ORD71088  | CUST5552     | 2025-01-11  | SKU315      | USB-C Fast Charger  | Electronics |         2 |          29 |
| OL01226       | ORD70611  | CUST5074     | 2025-01-30  | SKU302      | Cotton Crew T-Shirt | Apparel     |         3 |          22 |
| OL04171       | ORD72099  | CUST5372     | 2025-06-24  | SKU321      | Wall Mirror 24-inch | Home Decor  |         4 |          76 |
| OL03801       | ORD71903  | CUST5323     | 2025-03-25  | SKU314      | Smart Fitness Watch | Electronics |         2 |         129 |

## Sample `returns_raw.csv` (First 5 Rows)

| ReturnID   | OrderID   | ProductID   | ReturnDate   |   ReturnQty |   RefundAmount | ReturnReason     |
|:-----------|:----------|:------------|:-------------|------------:|---------------:|:-----------------|
| RET90711   | ORD71947  | SKU323      | 2025-04-04   |           1 |             28 | Wrong Item Sent  |
| RET90735   | ORD72021  | SKU303      | 2025-09-15   |           1 |            118 | Changed Mind     |
| RET90245   | ORD70643  | SKU308      | 2025-05-30   |           3 |            390 | Size / Fit Issue |
| RET90232   | ORD70620  | SKU323      | 2025-03-20   |           1 |             28 | SIZE / FIT ISSUE |
| RET90292   | ORD70765  | SKU318      | 2025-01-23   |           1 |             55 | Size / Fit Issue |

## Star Schema Data Dictionary

| Table               | Column       | Type         | Description                      | Example / Rule    |
|:--------------------|:-------------|:-------------|:---------------------------------|:------------------|
| fact_orders         | OrderLineID  | VARCHAR2(20) | Primary key for order line       | OL00001           |
| fact_orders         | OrderID      | VARCHAR2(20) | Order identifier                 | ORD70001          |
| fact_orders         | CustomerID   | VARCHAR2(15) | Customer identifier              | CUST5001          |
| fact_orders         | ProductID    | VARCHAR2(15) | FK to dim_product                | SKU301            |
| fact_orders         | SoldQty      | NUMBER(10)   | Positive units sold              | 3                 |
| fact_orders         | GrossRevenue | NUMBER(12,2) | SoldQty * UnitPrice              | 162.00            |
| fact_returns        | ReturnID     | VARCHAR2(20) | Primary key for matched return   | RET90001          |
| fact_returns        | OrderID      | VARCHAR2(20) | Matched OrderID                  | ORD70001          |
| fact_returns        | ProductID    | VARCHAR2(15) | FK to dim_product                | SKU301            |
| fact_returns        | ReturnQty    | NUMBER(10)   | Positive returned units          | 1                 |
| fact_returns        | RefundAmount | NUMBER(12,2) | Refund issued in USD             | 54.00             |
| fact_returns        | ReturnReason | VARCHAR2(60) | Standardized return reason       | Size / Fit Issue  |
| fact_returns        | ReturnType   | VARCHAR2(25) | Full / Partial / Repeated Return | Partial Return    |
| fact_orphan_returns | OrphanReason | VARCHAR2(40) | Why return failed order match    | OrderID Not Found |
| dim_product         | ProductID    | VARCHAR2(15) | Primary key SKU                  | SKU301            |
| dim_product         | Category     | VARCHAR2(50) | Standardized category            | Apparel           |