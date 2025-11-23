SELECT
    YEAR(date_of_shipment) AS year,
    SUM(grand_total_inr) AS total_import_value,
    SUM(effective_quantity) AS total_quantity,
    ROUND(
        (SUM(grand_total_inr) - LAG(SUM(grand_total_inr)) 
            OVER (ORDER BY YEAR(date_of_shipment))) 
        / NULLIF(LAG(SUM(grand_total_inr)) 
            OVER (ORDER BY YEAR(date_of_shipment)), 0) * 100, 2
    ) AS yoy_growth_percent
FROM trade_data
GROUP BY YEAR(date_of_shipment)
ORDER BY YEAR(date_of_shipment);
