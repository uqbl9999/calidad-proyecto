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

## Qué decir durante cada acción

| Momento | Explicación para el público |
|---|---|
| Resumen | «El resumen permite ubicar las entidades principales. Para esta demostración voy a usar Ciudades, que tiene un formulario corto y nos permite completar las cuatro operaciones.» |
| Crear | «El ID identifica el registro y debe ser único. El formulario pide nombre y región. Al guardar, la nueva ciudad queda almacenada en PostgreSQL.» |
| Consultar | «Busco por el nombre de la ciudad. El panel consulta la colección y muestra los registros que coinciden. En una entidad con más filas, también puedo avanzar de página.» |
| Editar | «Cambio únicamente la región. El ID sigue siendo el mismo, así que la tabla muestra el registro original con la nueva región.» |
| Eliminar | «El panel me pide confirmar antes de borrar. Voy a eliminar la ciudad que acabamos de crear. Al volver al listado con la misma búsqueda, ya no aparece.» |

**Qué hacer si aparece un conflicto:** si el identificador de demostración ya está ocupado, usa otro ID libre. Si el servidor indica que una ciudad tiene dependencias, explica que PostgreSQL protege las referencias y continúa con la ciudad creada para esta demo. Si quieren comprobar persistencia durante la presentación, recarga la página después de editar y vuelve a buscar el nombre antes de borrar.

## Preparación

Antes de exponer, ejecutar `./iniciar.sh` desde la raíz del proyecto y mantener la terminal abierta. Comprobar que el panel liste registros y dejar Safari en el resumen.

**Pase al integrante 4:** «Vimos el CRUD desde el panel. Para cerrar, veremos qué casos se probaron en negocio y datos, y cómo leer los resultados.»
