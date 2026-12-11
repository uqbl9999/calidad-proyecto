# `dim_stores.csv`

El archivo contiene 15 filas y 8 columnas, una por tienda identificada por `store_id`. Las referencias de tienda de los pedidos y empleados existen en el maestro de tiendas. Cada uno de los 15 distritos observados corresponde a una ciudad.

## Aplicación de las formas normales

1. **1FN:** una fila describe una tienda; cada campo es un valor individual.
2. **2FN:** `store_id` es clave simple, así que no hay dependencias parciales.
3. **3FN:** ubicación se descompone en `DIM_DISTRICTS(district_id, district_name, city_id)` y `DIM_CITIES(city_id, city_name, region)`. La tienda conserva `district_id` como FK y no repite ciudad ni región.

**Destino:** `DIM_STORES` mantiene nombre, distrito asociado, año de apertura, superficie y tipo de tienda.
