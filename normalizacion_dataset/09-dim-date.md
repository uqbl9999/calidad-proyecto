# `dim_date.csv`

El archivo contiene 1,096 fechas diarias de 2022 a 2024 y `date_id` único. El valor de `order_date` coincide con `full_date` para los 12,000 pedidos; las fechas de devolución también están cubiertas.

## Aplicación de las formas normales

1. **1FN:** cada fila corresponde a un día calendario.
2. **2FN:** `date_id` es clave simple, así que no hay dependencias parciales.
3. **3FN:** `month_name` depende de `month`; `quarter_name`, de `quarter`; `day_name` e `is_weekend`, de `day_of_week`; además `quarter` depende de `month`. La tabla estricta conserva `date_id`, `full_date` e `is_ramadan`; los componentes calendario se derivan desde la fecha en una vista.

**Destino:** `DIM_DATE` se comparte desde pedidos y devoluciones. Los campos de calendario originales quedan en staging para preservar la fuente.
