-- Oracle SQL Reporting Views for Product Returns & Refund KPIs

CREATE OR REPLACE VIEW vw_product_return_kpis AS
WITH sold_agg AS (
    SELECT product_id, SUM(sold_qty) AS sold_qty, ROUND(SUM(gross_revenue), 2) AS gross_revenue
    FROM fact_orders
    GROUP BY product_id
),
ret_agg AS (
    SELECT product_id, SUM(return_qty) AS return_qty, ROUND(SUM(refund_amount), 2) AS refund_amount
    FROM fact_returns
    GROUP BY product_id
)
SELECT
    p.product_id,
    p.product_name,
    p.category,
    s.sold_qty,
    NVL(r.return_qty, 0) AS return_qty,
    s.gross_revenue,
    NVL(r.refund_amount, 0) AS refund_amount,
    ROUND(NVL(r.return_qty, 0) * 100.0 / s.sold_qty, 2) AS unit_return_rate_pct,
    ROUND(NVL(r.refund_amount, 0) * 100.0 / s.gross_revenue, 2) AS refund_leakage_pct
FROM dim_product p
JOIN sold_agg s ON p.product_id = s.product_id
LEFT JOIN ret_agg r ON p.product_id = r.product_id;

CREATE OR REPLACE VIEW vw_category_return_kpis AS
SELECT
    category,
    SUM(sold_qty) AS sold_qty,
    SUM(return_qty) AS return_qty,
    ROUND(SUM(gross_revenue), 2) AS gross_revenue,
    ROUND(SUM(refund_amount), 2) AS refund_amount,
    ROUND(SUM(return_qty) * 100.0 / SUM(sold_qty), 2) AS unit_return_rate_pct
FROM vw_product_return_kpis
GROUP BY category;
