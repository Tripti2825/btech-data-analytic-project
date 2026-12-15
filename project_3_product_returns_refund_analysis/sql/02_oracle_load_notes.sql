-- Oracle SQL Load Reference & Table Count Verification for Product Returns

/* SQL*Loader reference for fact_orders.csv & fact_returns.csv:
LOAD DATA
INFILE 'data/cleaned/fact_orders.csv'
INTO TABLE fact_orders
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
(order_line_id, order_id, customer_id, product_id, date_key, sold_qty, unit_price, gross_revenue)
*/

SELECT 'dim_product'         AS table_name, COUNT(*) AS row_cnt FROM dim_product
UNION ALL
SELECT 'dim_date'            AS table_name, COUNT(*) AS row_cnt FROM dim_date
UNION ALL
SELECT 'fact_orders'         AS table_name, COUNT(*) AS row_cnt FROM fact_orders
UNION ALL
SELECT 'fact_returns'        AS table_name, COUNT(*) AS row_cnt FROM fact_returns
UNION ALL
SELECT 'fact_orphan_returns' AS table_name, COUNT(*) AS row_cnt FROM fact_orphan_returns;
