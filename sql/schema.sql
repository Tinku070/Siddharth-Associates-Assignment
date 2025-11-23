CREATE TABLE trade_data (
    id INT AUTO_INCREMENT PRIMARY KEY,

    port_code VARCHAR(20),
    date_of_shipment DATE,
    iec VARCHAR(20),
    hs_code VARCHAR(20),

    goods_description TEXT,
    quantity DOUBLE,
    unit VARCHAR(20),

    invoice_value_inr DOUBLE,
    duty_paid_inr DOUBLE,

    supplier_name VARCHAR(255),
    country_of_origin VARCHAR(255),
    currency VARCHAR(20),
    exchange_rate DOUBLE,

    gross_weight DOUBLE,
    net_weight DOUBLE,

    -- Cleaning fields
    quantity_clean DOUBLE,
    unit_clean VARCHAR(20),
    invoice_value_inr_clean DOUBLE,
    duty_paid_inr_clean DOUBLE,

    -- Parsing fields
    capacity_spec VARCHAR(50),
    model_number_guess VARCHAR(100),
    embedded_pack_qty DOUBLE,
    qty_in_bracket DOUBLE,
    unit_price_usd DOUBLE,

    -- Feature engineering fields
    grand_total_inr DOUBLE,
    effective_quantity DOUBLE,
    landed_cost_per_unit DOUBLE,
    category VARCHAR(50),
    sub_category VARCHAR(50),

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
