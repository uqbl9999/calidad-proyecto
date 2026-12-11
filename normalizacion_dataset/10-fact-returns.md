# `fact_returns.csv`

El archivo tiene 1,056 filas y 7 columnas. Cada fila representa una devolución identificada por `return_id`; todas las referencias a pedidos existen. En el archivo revisado, cada pedido tiene como máximo un registro de devolución.

## Aplicación de las formas normales

1. **1FN:** una fila por evento de devolución y valores escalares.
2. **2FN:** `return_id` es una PK de una columna, sin dependencias parciales.
3. **3FN:** motivo, importe, método y estado describen el evento identificado por `return_id`. `order_id` y `return_date_id` son FKs, sin duplicar atributos del pedido ni de la fecha.

**Destino:** `FACT_RETURNS`, relacionada con `FACT_ORDERS` y `DIM_DATE`. `UNIQUE(order_id)` es una regla observada que solo debe imponerse si el negocio garantiza máximo una devolución por pedido.
