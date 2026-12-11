# `dim_customers.csv`

El archivo tiene 3,050 filas y 10 columnas, pero contiene 3,000 `customer_id` distintos. Las 50 filas excedentes son duplicados exactos. Hay 2,945 IDs referenciados por pedidos y 55 clientes sin pedido. El campo `email` está vacío en 382 filas.

## Aplicación de las formas normales

1. **1FN:** una fila representa un cliente. `email` vacío se representa como `NULL` en carga cuando sea posible.
2. **2FN:** la clave simple `customer_id` no tiene dependencias parciales.
3. **3FN:** los atributos descriptivos dependen del cliente. En los registros revisados, `city → region`; región se traslada a `DIM_CITIES` y clientes guardan `city_id` como FK. No se impone unicidad a correo ni teléfono sin regla del negocio.

**Destino:** deduplicar antes de imponer PK; conservar clientes sin pedidos y permitir correo nulo.
