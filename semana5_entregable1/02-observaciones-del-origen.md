# 2. Observaciones de calidad e integridad

- Al combinar las dos particiones se obtienen 12,000 `order_id` únicos. El conteo por año es 3,955 (2022), 3,987 (2023) y 4,058 (2024).
- Las 25,099 líneas de detalle se vinculan con pedidos existentes y los 345 productos del catálogo. Cada pedido tiene entre una y cinco líneas; no se repite `(order_id, product_id)`.
- `order_date` coincide con `dim_date.full_date` en los 12,000 pedidos. Las 1,056 fechas de devolución existen en el calendario.
- `dim_customers.csv` tiene 3,050 filas y 3,000 IDs. Las 50 filas excedentes son duplicados exactos. Hay 2,945 IDs de cliente referenciados por pedidos y 55 IDs sin pedidos. Además, 382 correos están vacíos.
- `employee_id` está vacío en 632 pedidos. Todos los IDs no vacíos existen en `dim_employees`; los 216 empleados tienen una tienda válida.
- Cada ciudad observada en clientes y tiendas corresponde a una sola región (13 nombres de ciudad compartidos, sin conflictos de región).
- Cada subcategoría de producto observada corresponde a una sola categoría (15 subcategorías y 2 categorías).
- 1,063 pedidos tienen estado `Returned`, mientras que hay 1,056 pedidos con un registro de devolución; siete pedidos marcados como devueltos no tienen fila en `fact_returns`.
- En las 25,099 líneas, el precio de venta y los importes de línea se derivan exactamente de precio, descuento, cantidad y costo. Las sumas por pedido coinciden con `total_revenue` y `total_cost` para los 12,000 pedidos.
- `unit_price_text` coincide con el precio numérico en los 345 productos. En 308 nombres de producto aparecen tres segmentos separados por `|`; los otros 37 no tienen ese formato.

Estas observaciones condicionan las claves, nulabilidad y atributos que se almacenan en el modelo normalizado.
