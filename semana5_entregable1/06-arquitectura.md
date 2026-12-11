# 6. Arquitectura de tres capas

Lotus Retail usa React y Flask para presentar y gestionar el modelo relacional. PostgreSQL conserva las doce entidades cargadas desde los nueve CSV.

```mermaid
flowchart LR
    U[Usuario] --> R[React]
    R -->|HTTP y JSON| F[Flask y Swagger]
    F -->|Entradas validadas| N[Servicios de negocio]
    N -->|Operaciones en transacción| D[Repositorios psycopg]
    D --> P[(PostgreSQL)]
    C[CSV originales] --> I[Importación inicial]
    I --> P
```

| Capa | Componentes | Responsabilidades |
|---|---|---|
| Presentación | React, rutas Flask, Swagger UI | Formularios, búsquedas, páginas de resultados, estados HTTP y documentación. |
| Negocio | `backend/business.py` | Validación de tipos, campos requeridos, claves inmutables, reglas de fecha y cantidades. Coordina cada escritura. |
| Datos | `backend/data.py`, PostgreSQL y migraciones SQL | Consultas parametrizadas, restricciones, paginación, importación transaccional y vistas derivadas. |

Al editar un detalle, el panel envía un PATCH a Flask. Negocio valida los campos y consulta el registro en una transacción. PostgreSQL aplica las restricciones y la respuesta incorpora los nuevos importes calculados por la vista. El panel vuelve a consultar la lista tras guardar.

## Entidades y clasificación

| Tipo | Entidades | Criterio |
|---|---|---|
| Fuertes | Ciudades, categorías, fechas, clientes, productos, tiendas, empleados, pedidos | Tienen identidad propia en el modelo. Algunas requieren referencias para describir su contexto. |
| Débiles por dependencia de existencia | Distritos, subcategorías, devoluciones | Requieren respectivamente una ciudad, una categoría o un pedido. Se conserva la clave sustituta del modelo publicado. En el sentido E-R estricto estas claves hacen que la dependencia sea de existencia y no de identificación. |
| Asociativas | Detalles de pedido | Vinculan pedidos y productos, con cantidad, precio histórico, descuento y costo. El detalle conserva su ID original. |

## Decisiones de implementación

- Cada entidad tiene operaciones de listar, consultar, crear, editar y eliminar. Los catálogos se administran desde el mismo panel.
- Las FK son restrictivas al borrar y la clave primaria es inmutable. El pedido puede existir temporalmente sin detalles mientras se registran las líneas.
- El modelo implementa una devolución por pedido, el máximo observado en el dataset original.
- Los títulos con tres segmentos se interpretan como nombre, variante y talla para la carga académica. Los originales siguen disponibles en los CSV.
- Las migraciones PostgreSQL versionan tablas, restricciones, índices y vistas. La carga se registra aparte y se ejecuta una sola vez por base.
