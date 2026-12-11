# `dim_employees.csv`

El archivo tiene 216 filas y 8 columnas, una por empleado con `employee_id` único. Todos los empleados apuntan a una tienda existente. En pedidos, 632 valores de `employee_id` están vacíos; todos los no vacíos existen en este maestro.

## Aplicación de las formas normales

1. **1FN:** una fila por empleado y valores individuales en las columnas.
2. **2FN:** `employee_id` es clave simple, sin dependencia parcial.
3. **3FN:** nombre, género, cargo, fecha de contratación y salario dependen de `employee_id`. `store_id` es una FK de tienda asignada, sin copiar datos descriptivos de la tienda. Los salarios varían dentro de los cargos observados, por lo que `role` no se usa como clave ni como determinante del salario.

**Destino:** `DIM_EMPLOYEES`; los pedidos sin empleado se representan con FK nula o miembro desconocido según regla de carga, sin inventar una persona.
