# Formas normales y enfoque

- **Primera forma normal (1FN):** cada atributo contiene un valor atómico respecto del dominio definido, cada fila tiene una clave y no se almacenan grupos repetidos en una columna.
- **Segunda forma normal (2FN):** está en 1FN y cada atributo no clave depende de la clave completa. La dependencia parcial solo puede ocurrir con claves compuestas.
- **Tercera forma normal (3FN):** está en 2FN y ningún atributo no clave depende transitivamente de la clave a través de otro atributo no clave.

El origen ya separa hechos y dimensiones, pero eso no garantiza que cada tabla esté en 3FN. La propuesta relacional descompone jerarquías observadas (categoría-subcategoría y ciudad-región), quita valores calculables y conserva los CSV originales como staging. Las dimensiones de fecha de un esquema estrella pueden guardar atributos redundantes por conveniencia analítica; aquí se presenta la versión normalizada y se derivan los atributos calendario en una vista.

Hallazgos de carga: 50 filas duplicadas por `customer_id`, 382 correos vacíos y 632 pedidos sin `employee_id`. Los totales de pedidos y líneas son derivables del detalle. Las notas siguientes analizan individualmente cada CSV.
