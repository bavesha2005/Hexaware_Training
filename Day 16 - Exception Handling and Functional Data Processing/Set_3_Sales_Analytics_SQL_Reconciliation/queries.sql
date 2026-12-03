-- SQL Server equivalents for the synthetic sales.csv data.
-- Load the CSV into dbo.SalesOrders first. The example excludes missing prices,
-- matching the Python pipeline's DataQualityError handling.

-- 1. Revenue per category
SELECT category, SUM(price * quantity) AS revenue
FROM dbo.SalesOrders WHERE price IS NOT NULL GROUP BY category ORDER BY category;

-- 2. Top-N customers
SELECT TOP (3) customer_id, SUM(price * quantity) AS revenue
FROM dbo.SalesOrders WHERE price IS NOT NULL
GROUP BY customer_id ORDER BY revenue DESC, customer_id;

-- 3. High-/low-value order partition (threshold = 5000)
SELECT order_id, price * quantity AS revenue,
       CASE WHEN price * quantity >= 5000 THEN 'HIGH' ELSE 'LOW' END AS value_band
FROM dbo.SalesOrders WHERE price IS NOT NULL;

-- 4. Month-wise sales
SELECT CONVERT(char(7), order_date, 120) AS sales_month, SUM(price * quantity) AS revenue
FROM dbo.SalesOrders WHERE price IS NOT NULL
GROUP BY CONVERT(char(7), order_date, 120) ORDER BY sales_month;

-- 5. Repeat customers
SELECT customer_id FROM dbo.SalesOrders WHERE price IS NOT NULL
GROUP BY customer_id HAVING COUNT(*) > 1 ORDER BY customer_id;

-- 6. Average basket value
SELECT AVG(CAST(price * quantity AS decimal(18,2))) AS average_basket
FROM dbo.SalesOrders WHERE price IS NOT NULL;

-- Multi-level grouping: region -> city -> order count
SELECT region, city, COUNT(*) AS order_count
FROM dbo.SalesOrders WHERE price IS NOT NULL
GROUP BY region, city ORDER BY region, city;
