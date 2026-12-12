# Integrante 3 — Presentación del software y demo

**Tiempo sugerido:** 4 minutos.

## Guion

«El panel de Lotus Retail permite consultar y administrar los registros. El resumen muestra los conteos y el menú agrupa las entidades. Haré un CRUD completo sobre un registro de demostración en Ciudades.»

## Demo en vivo

1. Abrir el [panel](http://127.0.0.1:5050/) y mostrar el resumen. Entrar a **Ciudades**.
2. Buscar `Ciudad Demo QA` y comprobar que el ID `9001` esté libre. Si ya existe, usar otro ID libre.
3. Pulsar **Nuevo registro**. Ingresar ID `9001`, nombre `Ciudad Demo QA` y región `Región Demo`. Guardar.
4. Buscar `Ciudad Demo QA` y mostrar la fila encontrada.
5. Pulsar **Editar**, cambiar la región a `Región Actualizada` y comprobar que aparece el cambio en la tabla.
6. Pulsar **Eliminar**, confirmar y mostrar que la fila desapareció. Eliminar únicamente el registro creado durante la demo.
7. Si queda tiempo, abrir **Detalles de pedido** y señalar los identificadores de pedido y producto, la cantidad y el importe de línea.

## Preparación

Antes de exponer, ejecutar `./iniciar.sh` desde la raíz del proyecto y mantener la terminal abierta. Comprobar que el panel liste registros y dejar Safari en el resumen.

**Pase al integrante 4:** «Vimos el CRUD desde el panel. Para cerrar, veremos qué casos se probaron en negocio y datos, y cómo leer los resultados.»
