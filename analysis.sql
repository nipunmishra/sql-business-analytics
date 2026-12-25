-- SQLite 3.25+ | all financial values in INR (integer rupees).
-- Grain: one row per completed or refunded order.
DROP VIEW IF EXISTS recognized_orders;
CREATE VIEW recognized_orders AS
SELECT order_id, customer_id, order_date, channel, category, gross_inr, refund_inr,
       gross_inr-refund_inr AS net_inr
FROM orders WHERE status='completed';

-- Q1: monthly recognized revenue and change from the prior observed month.
WITH monthly AS (
  SELECT substr(order_date,1,7) month, COUNT(*) orders, SUM(net_inr) revenue
  FROM recognized_orders GROUP BY 1
), trend AS (
  SELECT *, LAG(revenue) OVER (ORDER BY month) prior_revenue FROM monthly
)
SELECT month,orders,revenue,ROUND(100.0*(revenue-prior_revenue)/NULLIF(prior_revenue,0),2) mom_pct
FROM trend ORDER BY month;

-- Q2: category contribution and rank within channel.
WITH totals AS (
 SELECT channel,category,SUM(net_inr) net_revenue
 FROM recognized_orders GROUP BY 1,2
)
SELECT *, DENSE_RANK() OVER (PARTITION BY channel ORDER BY net_revenue DESC) category_rank,
 ROUND(100.0*net_revenue/NULLIF(SUM(net_revenue) OVER(PARTITION BY channel),0),2) channel_share_pct
FROM totals ORDER BY channel,category_rank,category;

-- Q3: monthly customer cohorts and activity in subsequent calendar months.
WITH first_purchase AS (
 SELECT customer_id, MIN(substr(order_date,1,7)) cohort_month
 FROM recognized_orders GROUP BY customer_id
), activity AS (
 SELECT DISTINCT customer_id, substr(order_date,1,7) activity_month FROM recognized_orders
), sizes AS (
 SELECT cohort_month, COUNT(*) cohort_size FROM first_purchase GROUP BY 1
)
SELECT f.cohort_month,a.activity_month,s.cohort_size,COUNT(*) active_customers,
 ROUND(100.0*COUNT(*)/s.cohort_size,2) retention_pct
FROM activity a JOIN first_purchase f USING(customer_id)
JOIN sizes s ON s.cohort_month=f.cohort_month
GROUP BY 1,2,3 ORDER BY 1,2;

-- Q4: repeat purchase and refund rates by acquisition channel.
WITH ranked AS (
 SELECT *, ROW_NUMBER() OVER(PARTITION BY customer_id ORDER BY order_date,order_id) first_rank,
 COUNT(*) OVER(PARTITION BY customer_id) order_count FROM recognized_orders
)
SELECT channel acquisition_channel, COUNT(*) customers,
 SUM(order_count>1) repeat_customers,
 ROUND(100.0*SUM(order_count>1)/COUNT(*),2) repeat_pct
FROM ranked WHERE first_rank=1 GROUP BY channel ORDER BY channel;

SELECT channel,COUNT(*) orders,SUM(refund_inr>0) refunded_orders,
 ROUND(100.0*SUM(refund_inr)/NULLIF(SUM(gross_inr),0),2) refund_value_pct
FROM recognized_orders GROUP BY channel ORDER BY channel;
