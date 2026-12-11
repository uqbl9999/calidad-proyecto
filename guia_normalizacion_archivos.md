# Proceso de normalización del dataset minorista

El dataset de `archive-3` contiene hechos de ventas, detalle y devoluciones, además de dimensiones de clientes, productos, tiendas, empleados y fechas. Los dos archivos anuales de pedidos son particiones del mismo hecho. Cada CSV tiene su nota individual; una nota final resume las relaciones entre ellos.

- [Formas normales y enfoque](normalizacion_dataset/01-formas-normales.md)
- [`fact_orders_2022_2023.csv`](normalizacion_dataset/02-fact-orders-2022-2023.md)
- [`fact_orders_2024.csv`](normalizacion_dataset/03-fact-orders-2024.md)
- [`fact_order_details.csv`](normalizacion_dataset/04-fact-order-details.md)
- [`dim_customers.csv`](normalizacion_dataset/05-dim-customers.md)
- [`dim_products.csv`](normalizacion_dataset/06-dim-products.md)
- [`dim_stores.csv`](normalizacion_dataset/07-dim-stores.md)
- [`dim_employees.csv`](normalizacion_dataset/08-dim-employees.md)
- [`dim_date.csv`](normalizacion_dataset/09-dim-date.md)
- [`fact_returns.csv`](normalizacion_dataset/10-fact-returns.md)
- [Relaciones entre archivos y supuestos](normalizacion_dataset/11-relaciones-y-supuestos.md)

Los archivos originales están en [dataset_lotus_retail](dataset_lotus_retail/). El modelo relacional completo está en [Semana 5 — Entregable 1](semana5_entregable1.md).
