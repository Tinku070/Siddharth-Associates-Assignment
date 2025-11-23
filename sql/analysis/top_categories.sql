SELECT
    category,
    SUM(grand_total_inr) AS total_value
FROM trade_data
GROUP BY category
ORDER BY total_value DESC;
