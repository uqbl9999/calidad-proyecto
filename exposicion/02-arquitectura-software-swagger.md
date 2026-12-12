# Integrante 2 — Arquitectura de software y Swagger

**Tiempo sugerido:** 4 minutos.

## Guion

«Organizamos el software en tres capas. En presentación, React muestra el panel y las rutas Flask traducen las solicitudes HTTP en llamadas al negocio. La capa de negocio valida los campos, aplica las reglas y coordina las escrituras. La capa de datos consulta PostgreSQL mediante repositorios y consultas parametrizadas.

Por ejemplo, cuando editamos un detalle de pedido, Flask recibe un PATCH. Negocio valida la cantidad y el descuento. El repositorio actualiza el registro y lee desde una vista que recalcula los importes. Flask devuelve el resultado en JSON.

Swagger documenta las operaciones para las doce entidades, agrupadas en fuertes, débiles y asociativas. Clientes es un ejemplo de entidad fuerte. Una devolución depende de un pedido. Un detalle de pedido vincula un pedido con un producto.»

## Qué mostrar

1. La [arquitectura de tres capas](../semana5_entregable1/06-arquitectura.md) y los archivos [app.py](../backend/app.py), [business.py](../backend/business.py) y [data.py](../backend/data.py).
2. Abrir [Swagger UI](http://127.0.0.1:5050/docs). Expandir `GET /api/clientes`, pulsar **Try it out**, poner `limit=2` y ejecutar. Señalar el estado `200` y los campos `items` y `total` del JSON.
3. Mostrar los esquemas de `POST /api/clientes` y `PATCH /api/clientes/{id}`. Explicar que el POST crea un registro y que PATCH modifica los campos enviados. Señalar el código `409` para conflictos de integridad.

**Pase al integrante 3:** «Acabamos de consultar el backend desde Swagger. Ahora veremos cómo se usan esas operaciones desde el panel.»
