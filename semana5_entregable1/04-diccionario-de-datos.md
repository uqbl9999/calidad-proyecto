# 4. Diccionario de datos

Tipos SQL portables propuestos. Importes monetarios: `DECIMAL(14,2)`; porcentajes: `DECIMAL(7,4)`. Los IDs de ciudad, distrito, categoría y subcategoría son sustitutos generados durante la carga. `NULL` indica dato ausente en la fuente.

## Hechos

### `FACT_ORDERS` — pedidos (12,000 filas)

| Columna | Tipo | Clave | Descripción |
|---|---|---|---|
| `order_id` | VARCHAR(20) | PK | Identificador único del pedido. |
| `date_id` | INTEGER | FK → DIM_DATE.date_id | Fecha del pedido. |
| `customer_id` | VARCHAR(20) | FK → DIM_CUSTOMERS.customer_id | Cliente asociado. |
| `store_id` | INTEGER | FK → DIM_STORES.store_id | Local donde ocurrió la transacción. |
| `employee_id` | VARCHAR(20) | FK → DIM_EMPLOYEES.employee_id, nullable | Empleado asociado; ausente en 632 pedidos. |
| `payment_method` | VARCHAR(40) | — | Método de pago. |
| `order_status` | VARCHAR(30) | — | Estado del pedido. |

Los totales se consultan mediante una vista que agrega las líneas asociadas al pedido.

### `FACT_ORDER_DETAILS` — líneas de pedido (25,099 filas)

| Columna | Tipo | Clave | Descripción |
|---|---|---|---|
| `detail_id` | VARCHAR(20) | PK | Identificador único de la línea. |
| `order_id` | VARCHAR(20) | FK → FACT_ORDERS.order_id | Pedido al que pertenece. |
| `product_id` | VARCHAR(20) | FK → DIM_PRODUCTS.product_id | Producto de la línea. |
| `quantity` | INTEGER | — | Unidades de la línea. |
| `unit_price` | DECIMAL(14,2) | — | Precio unitario previo al descuento según la transacción. |
| `discount_pct` | DECIMAL(7,4) | — | Porcentaje de descuento aplicado. |
| `unit_cost` | DECIMAL(14,2) | — | Costo unitario usado en la transacción. |

Una vista calcula `selling_price = unit_price × (1 − discount_pct / 100)`, `line_total_revenue = selling_price × quantity` y `line_total_cost = unit_cost × quantity`.

### `FACT_RETURNS` — devoluciones (1,056 filas)

| Columna | Tipo | Clave | Descripción |
|---|---|---|---|
| `return_id` | VARCHAR(20) | PK | Identificador de devolución. |
| `order_id` | VARCHAR(20) | FK → FACT_ORDERS.order_id, UNIQUE observado | Pedido asociado; aparece una vez como máximo en la fuente. |
| `return_date_id` | INTEGER | FK → DIM_DATE.date_id | Fecha derivada de `return_date`. |
| `return_reason` | VARCHAR(60) | — | Motivo registrado. |
| `return_amount` | DECIMAL(14,2) | — | Importe asociado a la devolución. |
| `refund_method` | VARCHAR(40) | — | Método de reembolso. |
| `return_status` | VARCHAR(30) | — | Estado de la devolución. |

## Dimensiones y catálogos

| Tabla | Clave y filas | Atributos |
|---|---|---|
| `DIM_CUSTOMERS` | PK `customer_id`; 3,000 IDs tras deduplicar | `full_name`, `gender`, `birth_date`, `phone`, `email` (nullable; 382 vacíos), `city_id` (FK), `loyalty_tier`, `registration_date`. Email y teléfono no se imponen como únicos. |
| `DIM_CITIES` | PK generada `city_id`; 13 ciudades observadas | `city_name` (único en esta fuente), `region`. |
| `DIM_DISTRICTS` | PK generada `district_id`; 15 distritos observados | `district_name`, `city_id` (FK). |
| `DIM_PRODUCTS` | PK `product_id`; 345 filas | `product_name`, `color` y `size` (color/talla nullable para productos sin variante), `subcategory_id` (FK), `brand`, `unit_price`, `unit_cost`, `stock_qty`, `is_active`. Los componentes de nombre se extraen del título fuente si la regla se valida. |
| `DIM_SUBCATEGORIES` | PK generada `subcategory_id`; 15 subcategorías | `subcategory_name` (único en esta fuente), `category_id` (FK). |
| `DIM_CATEGORIES` | PK generada `category_id`; 2 categorías | `category_name` (único en esta fuente). |
| `DIM_STORES` | PK `store_id`; 15 filas | `store_name`, `district_id` (FK), `opening_year`, `size_sqm`, `store_type`. |
| `DIM_EMPLOYEES` | PK `employee_id`; 216 filas | `first_name`, `last_name`, `gender`, `role`, `store_id` (FK a tienda asignada), `hire_date`, `monthly_salary_egp`. |
| `DIM_DATE` | PK `date_id`; 1,096 filas | `full_date` (único), `is_ramadan`. Los campos calendario derivados se exponen en vista. |

Los archivos no declaran una moneda para todos los importes. `unit_price_text` y `monthly_salary_egp` indican EGP; la moneda de los demás campos monetarios se debe confirmar antes de interpretar o combinar importes.
