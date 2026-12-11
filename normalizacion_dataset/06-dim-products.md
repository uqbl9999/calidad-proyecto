# `dim_products.csv`

El archivo contiene 345 productos con `product_id` único, dos categorías y 15 subcategorías. Cada subcategoría observada corresponde a una categoría. En 308 valores de `product_name_raw` se usa el patrón de tres segmentos separados por `|`; 37 no tienen separadores. `unit_price_text` coincide con el formato textual del valor numérico `unit_price` en las 345 filas.

## Aplicación de las formas normales

1. **1FN:** los títulos con formato `nombre | variante | talla` contienen componentes que se modelan por separado si se valida la regla de parseo. El valor crudo se conserva en staging; los 37 nombres sin separadores requieren tratamiento distinto (por ejemplo, color y talla nulos).
2. **2FN:** `product_id` es una clave simple, sin dependencias parciales.
3. **3FN:** se observa `subcategory → category`. La categoría se mueve a `DIM_CATEGORIES`; `DIM_SUBCATEGORIES` referencia la categoría; `DIM_PRODUCTS` referencia la subcategoría. `unit_price_text` se omite por ser otra representación del precio numérico.

**Destino:** `DIM_PRODUCTS` guarda los componentes de producto, marca, precios, costo, stock y estado; además, tiene FK a `DIM_SUBCATEGORIES`.
