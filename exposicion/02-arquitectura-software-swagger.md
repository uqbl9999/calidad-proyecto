# Integrante 2 — Arquitectura de software y Swagger

**Tiempo sugerido:** 4 minutos.

## Guion

«Organizamos el software en tres capas. En presentación, React muestra el panel y las rutas Flask traducen las solicitudes HTTP en llamadas al negocio. La capa de negocio valida los campos, aplica las reglas y coordina las escrituras. La capa de datos consulta PostgreSQL mediante repositorios y consultas parametrizadas.

Por ejemplo, cuando editamos un detalle de pedido, Flask recibe un PATCH. Negocio valida la cantidad y el descuento. El repositorio actualiza el registro y lee desde una vista que recalcula los importes. Flask devuelve el resultado en JSON.

Swagger documenta las operaciones para las doce entidades, agrupadas en fuertes, débiles y asociativas. Clientes es un ejemplo de entidad fuerte. Una devolución depende de un pedido. Un detalle de pedido vincula un pedido con un producto.»

## Recorrido de una edición por las tres capas

Puedes usar este ejemplo como apoyo mientras señalas los archivos. Supón que el usuario cambia la cantidad de una línea a 3.

1. **Presentación.** React toma el valor del formulario y envía `PATCH /api/detalles/{id}` con `{"quantity": 3}`. Flask interpreta la ruta y el cuerpo JSON y entrega los datos al servicio de esa entidad. Al responder, React actualiza el listado.
2. **Negocio.** El servicio verifica que el identificador y los campos sean válidos, y que la cantidad sea un entero positivo. El PATCH conserva los campos que el usuario dejó fuera. Si el usuario envía cantidad 0, el servicio rechaza la operación con HTTP 400.
3. **Datos.** El repositorio ejecuta la actualización con parámetros y PostgreSQL aplica sus restricciones. La respuesta incluye los importes recalculados por la vista de detalles. Si la línea tiene precio 100, descuento de 10 % y costo 60, al dejar la cantidad en 3 el ingreso de línea es 270 y el costo total es 180.

**Cómo explicar la clasificación:** «Clientes tiene un identificador propio. Una devolución también tiene un identificador, pero depende de que exista el pedido al que pertenece. El detalle es asociativo porque vincula Pedido con Producto y guarda atributos propios de esa relación.»

## Cómo explicar lo que aparece en Swagger

- En una ruta de colección, `GET` lista registros y `POST` crea uno. Al agregar `/{id}`, `GET` consulta un registro, `PATCH` edita solo los campos enviados y `DELETE` lo elimina.
- Al ejecutar el listado con `limit=2`, `items` contiene hasta dos registros y `total` indica cuántos coinciden con la consulta completa. `offset` determina desde qué posición se devuelve la página.
- Un `201` indica creación. Un `204` indica eliminación y llega sin cuerpo. Un `404` señala que el registro no existe. Un `409` puede aparecer al borrar una ciudad que ya tiene distritos asociados.

## Qué mostrar

1. La [arquitectura de tres capas](../semana5_entregable1/06-arquitectura.md) y los archivos [app.py](../backend/app.py), [business.py](../backend/business.py) y [data.py](../backend/data.py).
2. Abrir [Swagger UI](http://127.0.0.1:5050/docs). Expandir `GET /api/clientes`, pulsar **Try it out**, poner `limit=2` y ejecutar. Señalar el estado `200` y los campos `items` y `total` del JSON.
3. Mostrar los esquemas de `POST /api/clientes` y `PATCH /api/clientes/{id}`. Explicar que el POST crea un registro y que PATCH modifica los campos enviados. Señalar el código `409` para conflictos de integridad.

**Pase al integrante 3:** «Acabamos de consultar el backend desde Swagger. Ahora veremos cómo se usan esas operaciones desde el panel.»
