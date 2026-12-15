# P4: Dataset Design — Product Returns and Refund Analysis

## Dataset Strategy
We generate two separate synthetic retail tables (`data/raw/orders_raw.csv` and `data/raw/returns_raw.csv`) using fixed seed `SEED = 42` via `scripts/01_generate_raw_data.py`.

---

## Tables, Columns, Types, and Row Counts

### 1. `orders_raw.csv` (~4,550 raw rows)
| Column | Data Type | Description |
| :--- | :--- | :--- |
| `OrderLineID` | `VARCHAR2(20)` | Unique order-line key |
| `OrderID` | `VARCHAR2(20)` | Order identifier (`ORD70001`+) |
| `CustomerID` | `VARCHAR2(15)` | Customer identifier |
| `OrderDate` | `VARCHAR2(30)` | Order date |
| `ProductID` | `VARCHAR2(15)` | Product SKU (`SKU301`–`SKU324`) |
| `ProductName` | `VARCHAR2(100)` | Product name |
| `Category` | `VARCHAR2(50)` | Category (`Apparel`, `Electronics`, `Footwear`, `Home Decor`) |
| `SoldQty` | `NUMBER(10)` | Quantity purchased |
| `UnitPrice` | `NUMBER(10,2)` | Price per unit in USD |

### 2. `returns_raw.csv` (~860 raw rows)
| Column | Data Type | Description |
| :--- | :--- | :--- |
| `ReturnID` | `VARCHAR2(20)` | Unique return identifier (`RET90001`+) |
| `OrderID` | `VARCHAR2(20)` | Referenced OrderID (contains missing/unmatched orphan IDs!) |
| `ProductID` | `VARCHAR2(15)` | Returned Product SKU |
| `ReturnDate` | `VARCHAR2(30)` | Return processed date |
| `ReturnQty` | `NUMBER(10)` | Units returned |
| `RefundAmount` | `NUMBER(10,2)` | Refund value in USD |
| `ReturnReason` | `VARCHAR2(60)` | Return reason (`Defective / Damaged`, `Size / Fit Issue`, `Wrong Item Sent`, `Not as Described`, `Changed Mind`, `Late Delivery`) |

---

## Injected Data-Quality Problems & Edge Cases
1. **Exact Duplicate Rows:** ~80 duplicate order lines and ~35 duplicate return lines.
2. **Missing & Invalid Values:** Missing `OrderID`/`ProductID` (~45 rows), invalid `SoldQty <= 0` / `UnitPrice <= 0` (~40 rows), invalid `ReturnQty <= 0` (~20 rows).
3. **Inconsistent Text:** Mixed casing/whitespace in `Category` (`" apparel "`, `"ELECTRONICS"`) and `ReturnReason` (`"size / fit issue"`, `"DEFECTIVE / DAMAGED "`, `"changed mind"`).
4. **Topic-Specific Edge Cases:**
   - **Orphan Returns (~45 rows):** Returns referencing non-existent `OrderID`s (`ORD999xx`) or a `(OrderID, ProductID)` pair never purchased in that order.
   - **Partial Returns:** Multi-unit orders (`SoldQty >= 3`) where only 1 or 2 units are returned (`ReturnQty < SoldQty`).
   - **Repeated Returns:** ~35 orders where a customer returned 1 unit on date $t_1$ and a 2nd unit of the same SKU on a later date $t_2$.
