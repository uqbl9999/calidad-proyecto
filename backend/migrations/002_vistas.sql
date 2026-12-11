CREATE VIEW v_fechas AS
SELECT *, EXTRACT(YEAR FROM full_date)::int AS year,
    EXTRACT(MONTH FROM full_date)::int AS month,
    EXTRACT(DAY FROM full_date)::int AS day,
    EXTRACT(QUARTER FROM full_date)::int AS quarter
FROM fechas;

CREATE VIEW v_detalles AS
SELECT *, ROUND(unit_price * (1 - discount_pct / 100), 6) AS selling_price,
    ROUND(unit_price * (1 - discount_pct / 100) * quantity, 6) AS line_total_revenue,
    unit_cost * quantity AS line_total_cost
FROM detalles;

CREATE VIEW v_pedidos AS
SELECT p.*, f.full_date AS order_date,
    COALESCE(d.total_revenue, 0) AS total_revenue,
    COALESCE(d.total_cost, 0) AS total_cost
FROM pedidos p JOIN fechas f ON f.date_id = p.date_id
LEFT JOIN LATERAL (
    SELECT SUM(line_total_revenue) AS total_revenue, SUM(line_total_cost) AS total_cost
    FROM v_detalles WHERE order_id = p.order_id
) d ON true;
