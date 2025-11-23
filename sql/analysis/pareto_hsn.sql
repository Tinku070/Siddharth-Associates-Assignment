SELECT
    hs_code,
    SUM(grand_total_inr) AS total_value,
    SUM(effective_quantity) AS volume
FROM trade_data
GROUP BY hs_code
ORDER BY total_value DESC
LIMIT 25;
