# Entregable 3 — Pruebas de negocio y datos

Las pruebas verifican la validación de entradas, los accesos a datos y el contrato HTTP de Lotus Retail. Se implementaron con `unittest` y se ejecutan desde la raíz del proyecto.

Se aplican particiones de equivalencia para entradas válidas, inválidas y opcionales, y valores de frontera para cantidades, porcentajes y paginación. Cada prueba sigue el patrón preparar, ejecutar y verificar. Las unitarias de negocio sustituyen el repositorio. Las unitarias de datos sustituyen el controlador para observar SQL y parámetros. La integración emplea PostgreSQL y crea un esquema temporal por ejecución.

## Entradas y salidas esperadas

| Capa | Entrada | Resultado esperado |
|---|---|---|
| Negocio | Ciudad con ID 70 y nombre `" Lima "` | Nombre normalizado a `Lima`. |
| Negocio | JSON vacío, incompleto, no objeto o con campos desconocidos | Rechazo HTTP 400. |
| Negocio | PATCH que modifica una clave primaria | Rechazo HTTP 400. |
| Negocio | Fecha `2023-02-29` o ID que no coincide con la fecha | Rechazo antes de escribir. |
| Negocio | Cambio parcial que deja el registro anterior al nacimiento | Rechazo según la combinación de valores nuevos y persistidos. |
| Negocio | Cantidad 0 o stock −1, descuento superior a 100 o con más de cuatro decimales | Rechazo. Descuento 100, stock 0 y empleado nulo son válidos. |
| Negocio | Límite 0, 101 o no numérico, desplazamiento negativo | Rechazo. Se acepta el límite 100. |
| Negocio | Registro inexistente o fallo de unicidad/FK del repositorio | HTTP 404 o 409 según el caso. |
| Datos | Búsqueda literal `Lima_100%` y página con límite 10 y desplazamiento 20 | Consulta con parámetros, conteo y página. |
| Datos | INSERT con texto `O'Higgins`, UPDATE sobre ID 70 | Valores separados del SQL e identificador parametrizado. |
| Datos | Pedido con fecha y total PostgreSQL de tipo `NUMERIC` | Lectura desde la vista, fecha ISO y número JSON. |
| Datos | Borrado de un ID inexistente | Cero filas afectadas. |
| Datos | Dataset de 3,000 clientes con fechas ISO y día/mes/año, incluida `17/08/1989` | Ambos formatos se convierten a fechas antes de insertar. |
| Datos | CSV con teléfono que comienza en cero y empleado vacío | Se conservan cadena y campo vacío durante la lectura inicial. |
| Datos e integración | Migrar y cargar dos veces | Dos versiones aplicadas en la primera pasada, cero versiones pendientes después y conteos esperados de las doce entidades. |
| Datos e integración | Crear, consultar, editar y borrar un registro de cada entidad | HTTP 201, 200, 200, 204 y luego 404. |
| Datos e integración | FK inexistente, eliminación de una ciudad referenciada y segunda devolución del mismo pedido | HTTP 409 y restricciones vigentes. |
| Datos e integración | Buscar `ord0003830` | Un pedido, ingreso 840 y costo 460, calculados desde las líneas. |
| Presentación | Cargar contrato Swagger y enviar PATCH con ID numérico | CRUD de doce entidades documentado y llamada al servicio con los datos correspondientes. |

## Ejecución y resultados

Desde la raíz del proyecto, con las dependencias Python del [README](../README.md) instaladas:

```bash
python -m unittest discover -s tests -v
```

El detalle y el resumen aparecen en la terminal. Para guardarlos en un archivo, ejecuta `python -m unittest discover -s tests -v > resultados-pruebas.txt 2>&1`. Un fallo produce un código de salida diferente de cero.

Para incluir PostgreSQL con el servicio Compose en ejecución:

```bash
TEST_DATABASE_URL=postgresql://lotus:lotus@127.0.0.1:5434/lotus python -m unittest discover -s tests -v
```

En PowerShell, configura primero `$env:TEST_DATABASE_URL = "postgresql://lotus:lotus@127.0.0.1:5434/lotus"` y ejecuta el mismo comando de Python. El usuario de conexión necesita permiso para crear esquemas. Las pruebas eliminan únicamente su esquema temporal al finalizar.

## Resultado de la verificación de entrega

- Pasaron 21 pruebas unitarias y de contrato. El build de producción de React también finalizó correctamente.
- Las 3 pruebas automatizadas de integración quedaron pendientes en este entorno por falta de acceso a PostgreSQL. En el arranque local se confirmó que las dos migraciones se aplicaron.
- El listado, la apertura del formulario de edición y el flujo de borrado del panel se verificaron con respuestas de API simuladas.
