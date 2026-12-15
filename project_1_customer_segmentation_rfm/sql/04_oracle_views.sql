-- Oracle SQL Reporting Views for Power BI / Streamlit Consumption

CREATE OR REPLACE VIEW vw_customer_rfm_scores AS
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
        ROUND(SUM(f.net_amount), 2) AS monetary
    FROM fact_transactions f
    JOIN dim_customer c ON f.customer_id = c.customer_id
    GROUP BY f.customer_id, c.country
),
rfm_scored AS (
    SELECT
        customer_id,
        country,
        recency_days,
        frequency,
        monetary,
        NTILE(5) OVER (ORDER BY recency_days DESC, customer_id DESC) AS r_score,
        NTILE(5) OVER (ORDER BY frequency ASC, monetary ASC, customer_id ASC) AS f_score,
        NTILE(5) OVER (ORDER BY monetary ASC, customer_id ASC) AS m_score
    FROM customer_metrics
)
SELECT
    customer_id,
    country,
    recency_days,
    frequency,
    monetary,
    r_score,
    f_score,
    m_score,
    CASE
        WHEN r_score >= 4 AND f_score >= 4 AND m_score >= 4 THEN 'Champions'
        WHEN r_score >= 3 AND f_score >= 3 THEN 'Loyal Customers'
        WHEN r_score >= 4 AND f_score <= 2 THEN 'Potential Loyalists'
        WHEN r_score <= 2 AND (f_score >= 3 OR m_score >= 3) THEN 'At Risk'
        ELSE 'Hibernating'
    END AS segment
FROM rfm_scored;

CREATE OR REPLACE VIEW vw_rfm_segment_kpis AS
SELECT
    segment,
    COUNT(*) AS customer_count,
    ROUND(SUM(monetary), 2) AS total_revenue,
    ROUND(AVG(recency_days), 2) AS avg_recency_days,
    ROUND(AVG(frequency), 2) AS avg_frequency
FROM vw_customer_rfm_scores
GROUP BY segment;
