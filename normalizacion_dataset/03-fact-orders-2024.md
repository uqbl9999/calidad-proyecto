# `fact_orders_2024.csv`

El archivo contiene 4,058 filas y 10 columnas, con una fila por pedido de 2024. `order_id` es único. Su esquema coincide con el de `fact_orders_2022_2023.csv`.

## Aplicación de las formas normales

1. **1FN:** cada fila representa un pedido y sus campos contienen valores escalares.
2. **2FN:** la clave simple `order_id` no genera dependencias parciales.
3. **3FN:** `date_id`, `customer_id`, `store_id` y `employee_id` referencian dimensiones. Los atributos descriptivos se mantienen en ellas. `order_date` coincide con `dim_date.full_date`, por lo que la tabla destino conserva una sola referencia temporal: `date_id`.

Los importes `total_revenue` y `total_cost` coinciden con la agregación de las líneas de detalle. Se calculan desde `FACT_ORDER_DETAILS` para evitar duplicarlos.

**Destino:** se integra en la misma tabla lógica `FACT_ORDERS` que `fact_orders_2022_2023.csv`; el nombre separado del archivo indica una partición de origen por período.
