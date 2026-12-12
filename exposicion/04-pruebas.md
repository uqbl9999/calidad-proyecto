# Integrante 4 — Pruebas y resultados

**Tiempo sugerido:** 4 minutos.

## Guion

«Usamos unittest. Para diseñar las pruebas partimos de las entradas de cada capa y definimos la respuesta esperada. Probamos entradas válidas, inválidas y valores de frontera.

En negocio, una cantidad de cero se rechaza y un descuento de 100 % se acepta. También probamos que la clave primaria no se pueda editar. La prueba de negocio sustituye el repositorio para aislar las validaciones.

En datos, probamos que una búsqueda con caracteres como el guion bajo y el porcentaje se envíe como parámetro. También probamos que fechas como 1989-08-17 y 17/08/1989 se conviertan al tipo fecha antes de cargar los clientes.

La suite de integración usa PostgreSQL real en un esquema temporal. Comprueba migraciones, carga, CRUD de las doce entidades y restricciones. Se activa con TEST_DATABASE_URL.»

## Tres casos para explicar en voz alta

| Capa | Entrada y preparación | Acción y resultado esperado |
|---|---|---|
| Negocio | Un detalle con `quantity: 0` y otro caso con `discount_pct: 100`. El repositorio se sustituye para aislar las reglas. | Ejecutamos la validación. Cero unidades se rechaza porque el mínimo es 1. Un descuento de 100 % se acepta porque es el máximo permitido. |
| Datos | Una búsqueda literal `Lima_100%`, con límite 10 y desplazamiento 20. La conexión se sustituye para observar la llamada. | Comprobamos que el texto, el límite y el desplazamiento se pasan como parámetros. El porcentaje y el guion bajo se tratan como caracteres de búsqueda literal. |
| Integración | Un esquema temporal en PostgreSQL, con migraciones y dataset cargado. | Intentamos borrar una ciudad que tiene un distrito asociado. Esperamos HTTP 409. En este caso se comprueba la restricción en la base real y su traducción a una respuesta de API. |

**Cómo explicar la metodología:** «Para cada caso preparamos los datos, ejecutamos una acción y comparamos el resultado obtenido con el esperado. Elegimos valores normales, entradas incorrectas y límites como 0, 1 y 100, según la regla. Las pruebas unitarias aíslan una parte del código. La integración recorre la aplicación hasta PostgreSQL».

**Cómo leer la salida:** `Ran 24 tests` indica que se contabilizaron 24 casos en total. Si el resumen muestra `OK (skipped=3)`, se aprobaron 21 y se omitieron 3. Si se configura la conexión de prueba, presenta el resultado que realmente devuelva la terminal.

## Qué mostrar

1. Abrir [el plan de pruebas](../semana5_entregable3/01-plan-de-pruebas.md) y explicar un caso de negocio y uno de datos con sus entradas y resultados esperados.
2. Desde la raíz, con las dependencias instaladas, ejecutar:

   ```bash
   .venv/bin/python -m unittest discover -s tests -v
   ```

3. Señalar `ok` para aprobadas y `skipped` para las de integración cuando falta la conexión de prueba. En la última verificación pasaron 21 pruebas unitarias y de contrato, y 3 quedaron omitidas en ese entorno.
4. Si PostgreSQL ya está disponible, ejecutar la suite completa y mostrar el resultado que indique la terminal:

   ```bash
   TEST_DATABASE_URL=postgresql://lotus:lotus@127.0.0.1:5434/lotus \
     .venv/bin/python -m unittest discover -s tests -v
   ```

**Cierre:** «El proyecto integra el dataset, las migraciones, una API documentada, un panel con CRUD y una suite que permite verificar las reglas y repetir las comprobaciones.»
