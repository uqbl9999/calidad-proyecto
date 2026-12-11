# 3. Modelo relacional propuesto

Se propone un modelo de doce tablas: tres hechos y nueve dimensiones o catálogos. Las particiones anuales de pedidos se integran en `FACT_ORDERS`. Los atributos derivados se calculan en vistas; las jerarquías de categoría y ubicación se representan mediante referencias explícitas.

```mermaid
erDiagram
    DIM_DATE ||--o{ FACT_ORDERS : fecha_pedido
    DIM_CUSTOMERS ||--o{ FACT_ORDERS : cliente
    DIM_STORES ||--o{ FACT_ORDERS : tienda_transaccion
    DIM_EMPLOYEES o|--o{ FACT_ORDERS : empleado
    DIM_STORES ||--o{ DIM_EMPLOYEES : tienda_asignada
    FACT_ORDERS ||--|{ FACT_ORDER_DETAILS : contiene
    DIM_PRODUCTS ||--o{ FACT_ORDER_DETAILS : producto
    DIM_SUBCATEGORIES ||--o{ DIM_PRODUCTS : clasifica
    DIM_CATEGORIES ||--o{ DIM_SUBCATEGORIES : agrupa
    DIM_CITIES ||--o{ DIM_CUSTOMERS : residencia
    DIM_CITIES ||--o{ DIM_DISTRICTS : contiene
    DIM_DISTRICTS ||--o{ DIM_STORES : ubica
    FACT_ORDERS ||--o| FACT_RETURNS : puede_tener
    DIM_DATE ||--o{ FACT_RETURNS : fecha_devolucion

    DIM_DATE {
        integer date_id PK
        date full_date UK
        boolean is_ramadan
    }
    DIM_CITIES {
        integer city_id PK
        varchar city_name UK
        varchar region
    }
    DIM_DISTRICTS {
        integer district_id PK
        varchar district_name
        integer city_id FK
    }
    DIM_CATEGORIES {
        integer category_id PK
        varchar category_name UK
    }
    DIM_SUBCATEGORIES {
        integer subcategory_id PK
        varchar subcategory_name UK
        integer category_id FK
    }
    DIM_CUSTOMERS {
        varchar customer_id PK
        varchar full_name
        varchar gender
        date birth_date
        varchar phone
        varchar email
        integer city_id FK
        varchar loyalty_tier
        date registration_date
    }
    DIM_PRODUCTS {
        varchar product_id PK
        varchar product_name
        varchar color
        varchar size
        integer subcategory_id FK
        varchar brand
        decimal unit_price
        decimal unit_cost
        integer stock_qty
        boolean is_active
    }
    DIM_STORES {
        integer store_id PK
        varchar store_name
        integer district_id FK
        integer opening_year
        decimal size_sqm
        varchar store_type
    }
    DIM_EMPLOYEES {
        varchar employee_id PK
        varchar first_name
        varchar last_name
        varchar gender
        varchar role
        integer store_id FK
        date hire_date
        decimal monthly_salary_egp
    }
    FACT_ORDERS {
        varchar order_id PK
        integer date_id FK
        varchar customer_id FK
        integer store_id FK
        varchar employee_id FK
        varchar payment_method
        varchar order_status
    }
    FACT_ORDER_DETAILS {
        varchar detail_id PK
        varchar order_id FK
        varchar product_id FK
        integer quantity
        decimal unit_price
        decimal discount_pct
        decimal unit_cost
    }
    FACT_RETURNS {
        varchar return_id PK
        varchar order_id FK
        integer return_date_id FK
        varchar return_reason
        decimal return_amount
        varchar refund_method
        varchar return_status
    }
```

**Decisiones de normalización:** `DIM_CITIES` separa la dependencia ciudad-región; `DIM_DISTRICTS` relaciona distritos con ciudades. Categoría y subcategoría se separan porque cada subcategoría observada pertenece a una categoría. Los campos de título con `|` se descomponen en nombre, color/variante y talla cuando la regla de parseo se valida; el valor crudo se conserva en staging. `DIM_DATE` conserva la fecha y la marca de Ramadán; los atributos calendario se derivan desde `full_date` en una vista.

`FACT_ORDERS` no almacena `order_date`, `total_revenue` ni `total_cost`: la fecha se obtiene de `date_id` y los totales se agregan desde el detalle. `FACT_ORDER_DETAILS` no almacena `selling_price` ni totales de línea, pues son calculables. La relación de devolución fue 0..1 por pedido en la fuente; `UNIQUE(order_id)` puede aplicarse si el negocio garantiza esa regla.

`FACT_ORDERS.store_id` identifica el local de la transacción; `DIM_EMPLOYEES.store_id` identifica el local asignado en el maestro. Coinciden en todos los pedidos con empleado informado, pero representan roles distintos según el significado de los campos fuente. Si la regla del negocio establece que son siempre el mismo dato, esa duplicación debe eliminarse del esquema. El empleado queda nullable para pedidos sin asignación registrada.
