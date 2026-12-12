# Integrante 4 — Pruebas y resultados

**Tiempo sugerido:** 4 minutos.

## Guion

«Usamos unittest. Para diseñar las pruebas partimos de las entradas de cada capa y definimos la respuesta esperada. Probamos entradas válidas, inválidas y valores de frontera.

En negocio, una cantidad de cero se rechaza y un descuento de 100 % se acepta. También probamos que la clave primaria no se pueda editar. La prueba de negocio sustituye el repositorio para aislar las validaciones.

En datos, probamos que una búsqueda con caracteres como el guion bajo y el porcentaje se envíe como parámetro. También probamos que fechas como 1989-08-17 y 17/08/1989 se conviertan al tipo fecha antes de cargar los clientes.

La suite de integración usa PostgreSQL real en un esquema temporal. Comprueba migraciones, carga, CRUD de las doce entidades y restricciones. Se activa con TEST_DATABASE_URL.»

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
