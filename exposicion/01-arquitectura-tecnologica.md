# Integrante 1 — Arquitectura tecnológica

**Tiempo sugerido:** 3 minutos.

## Guion

«Lotus Retail es un panel para administrar un dataset de ventas minoristas. Partimos de nueve archivos CSV y organizamos sus datos en doce entidades. La aplicación corre localmente y usa React, Flask y PostgreSQL.

React renderiza el panel en el navegador y envía solicitudes HTTP. Flask recibe esas solicitudes, devuelve JSON y también sirve el panel compilado. PostgreSQL conserva los registros y sus relaciones. Docker Compose arranca PostgreSQL 17 y usa un volumen para conservar los datos entre reinicios.

Las migraciones SQL crean las tablas, los índices, las restricciones y las vistas. Después, un comando separado importa el dataset. Por ejemplo, durante la carga se unifican las dos particiones de pedidos y se convierten las fechas de nacimiento de los clientes que vienen en dos formatos.»

## Qué mostrar

1. El recorrido `Navegador (React) → Flask → PostgreSQL`.
2. [compose.yaml](../compose.yaml) para señalar el servicio PostgreSQL y su volumen. Flask se ejecuta en el equipo y escucha en el puerto 5050.
3. [Migraciones](../backend/migrations/) para identificar `001_modelo.sql` y `002_vistas.sql`. Mostrar el comando `./iniciar.sh` sin volver a ejecutarlo si el panel ya está listo.

**Pase al integrante 2:** «Ya vimos qué tecnologías intervienen. Ahora veremos cómo se reparten las responsabilidades dentro del software y cómo se consulta su API.»
