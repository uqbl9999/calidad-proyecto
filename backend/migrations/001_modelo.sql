CREATE TABLE ciudades (
    city_id BIGINT NOT NULL PRIMARY KEY CHECK (city_id >= 1),
    city_name TEXT NOT NULL,
    region TEXT NOT NULL,
    UNIQUE (city_name)
);

CREATE TABLE categorias (
    category_id BIGINT NOT NULL PRIMARY KEY CHECK (category_id >= 1),
    category_name TEXT NOT NULL,
    UNIQUE (category_name)
);

CREATE TABLE fechas (
    date_id BIGINT NOT NULL PRIMARY KEY CHECK (date_id >= 1),
    full_date DATE NOT NULL,
    is_ramadan BOOLEAN NOT NULL,
    UNIQUE (full_date)
);

CREATE TABLE distritos (
    district_id BIGINT NOT NULL PRIMARY KEY CHECK (district_id >= 1),
    district_name TEXT NOT NULL,
    city_id BIGINT NOT NULL REFERENCES ciudades(city_id) ON DELETE RESTRICT CHECK (city_id >= 1),
    UNIQUE (city_id, district_name)
);

CREATE TABLE subcategorias (
    subcategory_id BIGINT NOT NULL PRIMARY KEY CHECK (subcategory_id >= 1),
    subcategory_name TEXT NOT NULL,
    category_id BIGINT NOT NULL REFERENCES categorias(category_id) ON DELETE RESTRICT CHECK (category_id >= 1),
    UNIQUE (subcategory_name)
);

CREATE TABLE clientes (
    customer_id TEXT NOT NULL PRIMARY KEY,
    full_name TEXT NOT NULL,
    gender TEXT NOT NULL,
    birth_date DATE NOT NULL,
    phone TEXT NOT NULL,
    email TEXT,
    city_id BIGINT NOT NULL REFERENCES ciudades(city_id) ON DELETE RESTRICT CHECK (city_id >= 1),
    loyalty_tier TEXT NOT NULL,
    registration_date DATE NOT NULL
);

CREATE TABLE productos (
    product_id TEXT NOT NULL PRIMARY KEY,
    product_name TEXT NOT NULL,
    color TEXT,
    size TEXT,
    subcategory_id BIGINT NOT NULL REFERENCES subcategorias(subcategory_id) ON DELETE RESTRICT CHECK (subcategory_id >= 1),
    brand TEXT NOT NULL,
    unit_price NUMERIC(14,2) NOT NULL CHECK (unit_price >= 0),
    unit_cost NUMERIC(14,2) NOT NULL CHECK (unit_cost >= 0),
    stock_qty BIGINT NOT NULL CHECK (stock_qty >= 0),
    is_active BOOLEAN NOT NULL
);

CREATE TABLE tiendas (
    store_id BIGINT NOT NULL PRIMARY KEY CHECK (store_id >= 1),
    store_name TEXT NOT NULL,
    district_id BIGINT NOT NULL REFERENCES distritos(district_id) ON DELETE RESTRICT CHECK (district_id >= 1),
    opening_year BIGINT NOT NULL CHECK (opening_year >= 1),
    size_sqm NUMERIC(14,2) NOT NULL CHECK (size_sqm >= 0),
    store_type TEXT NOT NULL
);

CREATE TABLE empleados (
    employee_id TEXT NOT NULL PRIMARY KEY,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    gender TEXT NOT NULL,
    role TEXT NOT NULL,
    store_id BIGINT NOT NULL REFERENCES tiendas(store_id) ON DELETE RESTRICT CHECK (store_id >= 1),
    hire_date DATE NOT NULL,
    monthly_salary_egp NUMERIC(14,2) NOT NULL CHECK (monthly_salary_egp >= 0)
);

CREATE TABLE pedidos (
    order_id TEXT NOT NULL PRIMARY KEY,
    date_id BIGINT NOT NULL REFERENCES fechas(date_id) ON DELETE RESTRICT CHECK (date_id >= 1),
    customer_id TEXT NOT NULL REFERENCES clientes(customer_id) ON DELETE RESTRICT,
    store_id BIGINT NOT NULL REFERENCES tiendas(store_id) ON DELETE RESTRICT CHECK (store_id >= 1),
    employee_id TEXT REFERENCES empleados(employee_id) ON DELETE RESTRICT,
    payment_method TEXT NOT NULL,
    order_status TEXT NOT NULL
);

CREATE TABLE detalles (
    detail_id TEXT NOT NULL PRIMARY KEY,
    order_id TEXT NOT NULL REFERENCES pedidos(order_id) ON DELETE RESTRICT,
    product_id TEXT NOT NULL REFERENCES productos(product_id) ON DELETE RESTRICT,
    quantity BIGINT NOT NULL CHECK (quantity >= 1),
    unit_price NUMERIC(14,2) NOT NULL CHECK (unit_price >= 0),
    discount_pct NUMERIC(7,4) NOT NULL CHECK (discount_pct >= 0) CHECK (discount_pct <= 100),
    unit_cost NUMERIC(14,2) NOT NULL CHECK (unit_cost >= 0)
);

CREATE TABLE devoluciones (
    return_id TEXT NOT NULL PRIMARY KEY,
    order_id TEXT NOT NULL REFERENCES pedidos(order_id) ON DELETE RESTRICT,
    return_date_id BIGINT NOT NULL REFERENCES fechas(date_id) ON DELETE RESTRICT CHECK (return_date_id >= 1),
    return_reason TEXT NOT NULL,
    return_amount NUMERIC(14,2) NOT NULL CHECK (return_amount >= 0),
    refund_method TEXT NOT NULL,
    return_status TEXT NOT NULL,
    UNIQUE (order_id)
);

CREATE TABLE importaciones (
    nombre TEXT PRIMARY KEY
);

CREATE INDEX idx_distritos_city_id ON distritos(city_id);

CREATE INDEX idx_subcategorias_category_id ON subcategorias(category_id);

CREATE INDEX idx_clientes_city_id ON clientes(city_id);

CREATE INDEX idx_productos_subcategory_id ON productos(subcategory_id);

CREATE INDEX idx_tiendas_district_id ON tiendas(district_id);

CREATE INDEX idx_empleados_store_id ON empleados(store_id);

CREATE INDEX idx_pedidos_date_id ON pedidos(date_id);

CREATE INDEX idx_pedidos_customer_id ON pedidos(customer_id);

CREATE INDEX idx_pedidos_store_id ON pedidos(store_id);

CREATE INDEX idx_pedidos_employee_id ON pedidos(employee_id);

CREATE INDEX idx_detalles_order_id ON detalles(order_id);

CREATE INDEX idx_detalles_product_id ON detalles(product_id);

CREATE INDEX idx_devoluciones_return_date_id ON devoluciones(return_date_id);
