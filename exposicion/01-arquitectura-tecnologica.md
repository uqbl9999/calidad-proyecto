# Integrante 1 — Arquitectura tecnológica

**Tiempo sugerido:** 3 minutos.

## Guion

«Lotus Retail es un panel para administrar un dataset de ventas minoristas. Partimos de nueve archivos CSV y organizamos sus datos en doce entidades. La aplicación corre localmente y usa React, Flask y PostgreSQL.

React renderiza el panel en el navegador y envía solicitudes HTTP. Flask recibe esas solicitudes, devuelve JSON y también sirve el panel compilado. PostgreSQL conserva los registros y sus relaciones. Docker Compose arranca PostgreSQL 17 y usa un volumen para conservar los datos entre reinicios.

Las migraciones SQL crean las tablas, los índices, las restricciones y las vistas. Después, un comando separado importa el dataset. Por ejemplo, durante la carga se unifican las dos particiones de pedidos y se convierten las fechas de nacimiento de los clientes que vienen en dos formatos.»

## Cómo explicar cada decisión

- **React y Vite.** React construye las tablas, los formularios y la navegación a partir de componentes. Por ejemplo, la vista de Clientes y la de Productos comparten el patrón de listado, búsqueda y edición. Vite compila el código y los estilos en archivos que Flask sirve al navegador.
- **Flask y HTTP.** Cuando alguien busca un cliente, el navegador envía una solicitud como `GET /api/clientes?q=Mansour&limit=15`. Flask recibe la búsqueda y devuelve una página de registros en JSON. En pantalla solo se renderiza esa página.
- **PostgreSQL.** Un pedido guarda referencias al cliente, la tienda y la fecha. PostgreSQL comprueba que esos registros existan. Esto mantiene las relaciones aunque el usuario opere desde Swagger o desde el panel. Los importes usan columnas `NUMERIC` y las fechas se almacenan como `DATE`.
- **Docker Compose.** El archivo `compose.yaml` define el servicio, el puerto local 5434 y un volumen. El volumen permite detener y volver a iniciar el contenedor conservando los registros. El panel se abre en el puerto 5050, que corresponde a Flask.
- **Migraciones y carga.** Primero se aplica `001_modelo.sql` para crear tablas y restricciones. Luego `002_vistas.sql` crea las consultas derivadas. La carga es un paso separado que registra cuándo se completó. Así, volver a ejecutar el arranque puede aplicar versiones pendientes y conservar los cambios hechos en el panel.

**Ejemplo para explicar en voz alta:** «La base conserva el precio, el descuento y la cantidad de cada línea. Con esos datos, una vista calcula el importe del detalle y otra agrupa los importes por pedido. Editar una línea cambia el total que se consulta, sin tener que escribir el total a mano.»

## Qué mostrar

1. El recorrido `Navegador (React) → Flask → PostgreSQL`.
2. [compose.yaml](../compose.yaml) para señalar el servicio PostgreSQL y su volumen. Flask se ejecuta en el equipo y escucha en el puerto 5050.
3. [Migraciones](../backend/migrations/) para identificar `001_modelo.sql` y `002_vistas.sql`. Mostrar el comando `./iniciar.sh` sin volver a ejecutarlo si el panel ya está listo.

**Pase al integrante 2:** «Ya vimos qué tecnologías intervienen. Ahora veremos cómo se reparten las responsabilidades dentro del software y cómo se consulta su API.»
