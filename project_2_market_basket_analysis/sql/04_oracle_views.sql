-- Oracle SQL Reporting Views for Market Basket Pair Matrix

CREATE OR REPLACE VIEW vw_mba_item_pairs AS
WITH total_baskets AS (
    SELECT COUNT(DISTINCT basket_id) AS n_baskets FROM fact_basket_lines
),
item_support AS (
    SELECT product_id, COUNT(DISTINCT basket_id) AS item_baskets
    FROM fact_basket_lines
    GROUP BY product_id
),
pair_counts AS (
    SELECT
        a.product_id AS product_a_id,
        b.product_id AS product_b_id,
        COUNT(*) AS pair_baskets
    FROM fact_basket_lines a
    JOIN fact_basket_lines b
      ON a.basket_id = b.basket_id
     AND a.product_id < b.product_id
    GROUP BY a.product_id, b.product_id
)
SELECT
    p.product_a_id,
    pa.product_name AS product_a,
    pa.category AS category_a,
    p.product_b_id,
    pb.product_name AS product_b,
    pb.category AS category_b,
    p.pair_baskets,
    ROUND(p.pair_baskets / t.n_baskets, 4) AS support,
    ROUND(p.pair_baskets / ia.item_baskets, 4) AS confidence_a_to_b,
    ROUND((p.pair_baskets / t.n_baskets) / ((ia.item_baskets / t.n_baskets) * (ib.item_baskets / t.n_baskets)), 4) AS lift
FROM pair_counts p
CROSS JOIN total_baskets t
JOIN item_support ia ON p.product_a_id = ia.product_id
JOIN item_support ib ON p.product_b_id = ib.product_id
JOIN dim_product pa ON p.product_a_id = pa.product_id
JOIN dim_product pb ON p.product_b_id = pb.product_id;
