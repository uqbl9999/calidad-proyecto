# Entregable 2 — Implementación de Lotus Retail

Lotus Retail es un panel de administración para un dataset de ventas minoristas. React muestra los registros y permite buscarlos, crearlos, editarlos y eliminarlos. Flask expone las operaciones por HTTP y PostgreSQL almacena el modelo normalizado. Swagger UI permite consultar y probar las operaciones de la API.

## Arquitectura implementada

| Capa | Componentes | Responsabilidad |
|---|---|---|
| Presentación | [React](../frontend/src/) y [rutas Flask](../backend/app.py) | Navegación por entidad, tablas paginadas, formularios, confirmación de borrado y respuestas JSON. |
| Negocio | [Servicios y validaciones](../backend/business.py) | Validar campos, tipos, cantidades, fechas y claves. Coordinar las escrituras y traducir errores de integridad a respuestas HTTP. |
| Datos | [Repositorios](../backend/data.py) y PostgreSQL | Ejecutar consultas parametrizadas, aplicar restricciones y consultar importes derivados mediante vistas. |

## CRUD por entidad

Cada ruta de colección admite listado con búsqueda y paginación (`GET`) y creación (`POST`). La ruta individual agrega `/{id}` y admite consulta (`GET`), actualización parcial (`PATCH`) y eliminación (`DELETE`).

| Tipo | Entidad | Ruta de colección | Clave primaria |
|---|---|---|---|
| Fuerte | Ciudades | `/api/ciudades` | `city_id` |
| Fuerte | Categorías | `/api/categorias` | `category_id` |
| Fuerte | Fechas | `/api/fechas` | `date_id` |
| Fuerte | Clientes | `/api/clientes` | `customer_id` |
| Fuerte | Productos | `/api/productos` | `product_id` |
| Fuerte | Tiendas | `/api/tiendas` | `store_id` |
| Fuerte | Empleados | `/api/empleados` | `employee_id` |
| Fuerte | Pedidos | `/api/pedidos` | `order_id` |
| Débil por dependencia de existencia | Distritos | `/api/distritos` | `district_id` |
| Débil por dependencia de existencia | Subcategorías | `/api/subcategorias` | `subcategory_id` |
| Débil por dependencia de existencia | Devoluciones | `/api/devoluciones` | `return_id` |
| Asociativa | Detalles de pedido | `/api/detalles` | `detail_id` |

Un distrito requiere una ciudad, una subcategoría requiere una categoría y una devolución requiere un pedido. Las tres entidades conservan sus claves propias. El detalle vincula un pedido con un producto y registra cantidad, precio unitario, descuento y costo.

El listado acepta `q`, `limit` y `offset`. Los códigos de éxito son `200` para listar, consultar y actualizar, `201` para crear y `204` para eliminar. La API devuelve `400` para entradas inválidas, `404` para recursos ausentes y `409` para conflictos de unicidad o referencias. Las claves primarias son inmutables y PostgreSQL protege los registros que tienen dependencias.

## Migraciones y carga de datos

| Archivo o comando | Función |
|---|---|
| [001_modelo.sql](../backend/migrations/001_modelo.sql) | Crea las tablas, restricciones e índices del modelo. |
| [002_vistas.sql](../backend/migrations/002_vistas.sql) | Crea vistas para el calendario, los importes de línea y los totales de pedido. |
| `flask --app backend.app db-upgrade` | Aplica las migraciones pendientes en orden y registra las versiones en `schema_migrations`. |
| `flask --app backend.app seed` | Importa los nueve CSV en una transacción y registra la carga para preservar las ediciones en ejecuciones posteriores. |

La carga combina ambas particiones de pedidos, deduplica clientes y convierte las fechas de nacimiento en formatos ISO y día/mes/año al tipo fecha de PostgreSQL.

## Ejecución y demostración

Con Docker Desktop abierto, ejecuta `./iniciar.sh` desde la raíz del proyecto. El script inicia PostgreSQL, prepara las dependencias, compila React, aplica migraciones, carga los datos y deja Flask en el puerto 5050. Los pasos manuales están en el [README](../README.md).

- [Panel React](http://127.0.0.1:5050/)
- [Swagger UI](http://127.0.0.1:5050/docs)
- [Especificación OpenAPI](http://127.0.0.1:5050/openapi.json)

Para demostrar el CRUD, abre **Ciudades**, crea un registro con un ID libre, búscalo por nombre, edita la región y elimina el registro de demostración. En Swagger UI, la opción **Try it out** permite repetir la secuencia en `/api/ciudades` y `/api/ciudades/{id}`.
