# Relaciones entre archivos y supuestos

## Mapeo de archivos a tablas

| Archivo de origen | Tabla(s) destino |
|---|---|
| `fact_orders_2022_2023.csv` | `FACT_ORDERS` |
| `fact_orders_2024.csv` | `FACT_ORDERS` |
| `fact_order_details.csv` | `FACT_ORDER_DETAILS` |
| `fact_returns.csv` | `FACT_RETURNS` |
| `dim_customers.csv` | `DIM_CUSTOMERS`, `DIM_CITIES` |
| `dim_products.csv` | `DIM_PRODUCTS`, `DIM_SUBCATEGORIES`, `DIM_CATEGORIES` |
| `dim_stores.csv` | `DIM_STORES`, `DIM_DISTRICTS`, `DIM_CITIES` |
| `dim_employees.csv` | `DIM_EMPLOYEES` |
| `dim_date.csv` | `DIM_DATE` |

## Supuestos que requieren validación

- No se documenta la procedencia externa del dataset; el análisis se limita a los CSV recibidos.
- `city → region` y `subcategory → category` son dependencias observadas en estos registros y sustentan las descomposiciones propuestas.
- Los títulos de 308 productos tienen tres componentes delimitados por `|`, pero su significado y el tratamiento de los 37 títulos sin separadores requieren validar la regla de extracción.
- Los totales de pedido se reproducen agregando el detalle; los valores calculados se ofrecen en vistas y los CSV permanecen intactos como staging.
- `FACT_ORDERS.store_id` es el local de la transacción y `DIM_EMPLOYEES.store_id` es la tienda asignada del empleado. Coinciden en todos los pedidos con empleado informado. Si el negocio establece que son el mismo atributo, debe evitarse almacenarlos dos veces.
- Hay 1,063 pedidos con estado `Returned` y 1,056 registros de devolución; siete pedidos no tienen evento correspondiente. Estado y devolución no se consideran equivalentes.
- Los IDs de ciudad, distrito, categoría y subcategoría se generan durante la carga.
- `unit_price_text` y `monthly_salary_egp` indican EGP; los demás importes no tienen moneda explícita en sus nombres y requieren confirmación antes de interpretarlos como EGP.
