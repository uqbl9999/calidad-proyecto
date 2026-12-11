# `fact_order_details.csv`

El archivo tiene 25,099 filas y 10 columnas. Cada fila representa una línea de producto; `detail_id` es único. Cada pedido tiene de una a cinco líneas y no se repite el par `(order_id, product_id)` en la copia analizada.

## Aplicación de las formas normales

1. **1FN:** cada fila es una partida y sus campos son valores individuales.
2. **2FN:** `detail_id` es una clave simple, así que no hay dependencia parcial. El par `(order_id, product_id)` también es único en esta copia, pero se conserva el ID de línea.
3. **3FN:** el nombre y la clasificación del producto se consultan desde `DIM_PRODUCTS`; los atributos del pedido, desde `FACT_ORDERS`. Cantidad, precio previo al descuento, descuento y costo unitario dependen de la partida.

Los valores `selling_price`, `line_total_revenue` y `line_total_cost` son derivables de los demás campos y coinciden con las fórmulas en las 25,099 filas. Se excluyen de la tabla destino normalizada y se calculan en una vista. Las agregaciones de esas líneas reproducen `total_revenue` y `total_cost` de los 12,000 pedidos.

**Destino:** `FACT_ORDER_DETAILS`, con `detail_id` como PK y FKs a pedidos y productos.
