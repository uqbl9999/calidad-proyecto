# 5. Alcance de la entrega

El entregable documenta nueve CSV de ventas minoristas, su grano, las anomalías de integridad, un modelo relacional normalizado de doce tablas y un diccionario de datos. Las dos particiones anuales se integran en `FACT_ORDERS`; el detalle y las devoluciones se mantienen separados. Las jerarquías de ciudad-región y categoría-subcategoría se representan con tablas propias.

La propuesta no modifica los CSV originales ni atribuye una procedencia no documentada. Deduplicación de clientes, valores nulos, parseo de títulos, moneda de los importes sin código y diferencias de estado de devolución se registran como decisiones de carga. Totales y atributos derivados se calculan en vistas.

La [arquitectura de tres capas](06-arquitectura.md) completa el diseño e identifica los componentes de la implementación.
