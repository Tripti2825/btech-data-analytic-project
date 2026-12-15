-- Oracle SQL Core Analysis: NTILE(5) RFM Scoring & Segment Aggregation

WITH ref_date_cte AS (
    SELECT MAX(TRUNC(invoice_date)) + 1 AS ref_date
    FROM fact_transactions
    WHERE order_status = 'Completed'
),
customer_metrics AS (
    SELECT
        f.customer_id,
        c.country,
        TRUNC((SELECT ref_date FROM ref_date_cte) - MAX(CASE WHEN f.order_status = 'Completed' THEN TRUNC(f.invoice_date) END)) AS recency_days,
        COUNT(DISTINCT CASE WHEN f.order_status = 'Completed' THEN f.invoice_no END) AS frequency,
        ROUND(SUM(f.net_amount), 2) AS monetary,
        SUM(CASE WHEN f.order_status = 'Cancelled' THEN 1 ELSE 0 END) AS refund_lines
    FROM fact_transactions f
    JOIN dim_customer c ON f.customer_id = c.customer_id
    GROUP BY f.customer_id, c.country
    HAVING COUNT(DISTINCT CASE WHEN f.order_status = 'Completed' THEN f.invoice_no END) >= 1
),
rfm_scored AS (
    SELECT
        customer_id,
        country,
        recency_days,
        frequency,
        monetary,
        refund_lines,
        NTILE(5) OVER (ORDER BY recency_days DESC, customer_id DESC) AS r_score,
        NTILE(5) OVER (ORDER BY frequency ASC, monetary ASC, customer_id ASC) AS f_score,
        NTILE(5) OVER (ORDER BY monetary ASC, customer_id ASC) AS m_score
    FROM customer_metrics
),
rfm_segmented AS (
    SELECT
        s.*,
        (TO_CHAR(r_score) || TO_CHAR(f_score) || TO_CHAR(m_score)) AS rfm_code,
        CASE
            WHEN r_score >= 4 AND f_score >= 4 AND m_score >= 4 THEN 'Champions'
            WHEN r_score >= 3 AND f_score >= 3 THEN 'Loyal Customers'
            WHEN r_score >= 4 AND f_score <= 2 THEN 'Potential Loyalists'
            WHEN r_score <= 2 AND (f_score >= 3 OR m_score >= 3) THEN 'At Risk'
            ELSE 'Hibernating'
        END AS segment
    FROM rfm_scored s
)
SELECT
    segment,
    COUNT(*) AS customer_count,
    ROUND(AVG(recency_days), 2) AS avg_recency_days,
    ROUND(AVG(frequency), 2) AS avg_frequency,
    ROUND(SUM(monetary), 2) AS total_revenue,
    ROUND(AVG(monetary), 2) AS avg_monetary
FROM rfm_segmented
GROUP BY segment
ORDER BY total_revenue DESC;
