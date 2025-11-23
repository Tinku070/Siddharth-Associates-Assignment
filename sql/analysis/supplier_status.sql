WITH supplier_years AS (
    SELECT
        supplier_name,
        YEAR(date_of_shipment) AS year
    FROM trade_data
    GROUP BY supplier_name, YEAR(date_of_shipment)
),
supplier_range AS (
    SELECT
        supplier_name,
        MIN(year) AS first_year,
        MAX(year) AS last_year
    FROM supplier_years
    GROUP BY supplier_name
)
SELECT
    supplier_name,
    first_year,
    last_year,
    CASE 
        WHEN last_year = YEAR(CURDATE()) THEN 'Active'
        ELSE 'Churned'
    END AS status
FROM supplier_range
ORDER BY status, supplier_name;
