# 1. Dataset de origen y estructura

Se revisaron los nueve CSV disponibles en `dataset_lotus_retail/`. El conjunto describe ventas minoristas mediante particiones de hechos y dimensiones. No se encontró documentación de procedencia externa dentro de la carpeta recibida; la fuente y la condición de datos reales o simulados no se pueden confirmar.

| Archivo | Filas | Columnas | Grano observado |
|---|---:|---:|---|
| `fact_orders_2022_2023.csv` | 7,942 | 10 | Una fila por pedido de 2022–2023 (`order_id` único). |
| `fact_orders_2024.csv` | 4,058 | 10 | Una fila por pedido de 2024 (`order_id` único). |
| `fact_order_details.csv` | 25,099 | 10 | Una fila por producto dentro del pedido (`detail_id` único). |
| `fact_returns.csv` | 1,056 | 7 | Una fila por devolución (`return_id` único). |
| `dim_customers.csv` | 3,050 | 10 | Registros de cliente; 3,000 IDs distintos debido a 50 copias exactas adicionales. |
| `dim_products.csv` | 345 | 10 | Una fila por producto (`product_id` único). |
| `dim_stores.csv` | 15 | 8 | Una fila por tienda (`store_id` único). |
| `dim_employees.csv` | 216 | 8 | Una fila por empleado (`employee_id` único). |
| `dim_date.csv` | 1,096 | 13 | Una fila por fecha (`date_id` único), 2022–2024. |

Los archivos de pedidos suman 12,000 pedidos únicos. El origen ya organiza los datos en hechos y dimensiones, pero incluye valores agregados o calculables y algunos atributos jerárquicos repetidos. La procedencia debe confirmarse con información externa si se requiere atribución.
