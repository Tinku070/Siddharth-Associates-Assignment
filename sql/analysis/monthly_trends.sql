SELECT
    YEAR(date_of_shipment) AS year,
    MONTH(date_of_shipment) AS month,
    SUM(grand_total_inr) AS total_value
FROM trade_data
GROUP BY YEAR(date_of_shipment), MONTH(date_of_shipment)
ORDER BY year, month;
