-- Oracle SQL Return-Rate Queries by Product, Category, Return Reason & Orphan Audit

-- 1. Product-level Return Rate (aggregating partial & repeated returns cleanly before joining)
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
    ROUND(NVL(r.return_qty, 0) * 100.0 / s.sold_qty, 2) AS unit_return_rate_pct
FROM dim_product p
JOIN sold_agg s ON p.product_id = s.product_id
LEFT JOIN ret_agg r ON p.product_id = r.product_id
ORDER BY unit_return_rate_pct DESC, p.product_id;

-- 2. Top 5 Return Reasons
SELECT
    return_reason,
    COUNT(*) AS return_events,
    SUM(return_qty) AS returned_units,
    ROUND(SUM(refund_amount), 2) AS total_refund_amount
FROM fact_returns
GROUP BY return_reason
ORDER BY returned_units DESC, total_refund_amount DESC
FETCH FIRST 5 ROWS ONLY;

-- 3. Orphan Returns Summary
SELECT
    orphan_reason,
    COUNT(*) AS orphan_count,
    ROUND(SUM(refund_amount), 2) AS orphan_refund_exposure
FROM fact_orphan_returns
GROUP BY orphan_reason;
