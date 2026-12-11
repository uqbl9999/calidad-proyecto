# Lotus Retail

Panel académico de gestión de ventas minoristas. Incluye el dataset original, el modelo normalizado de doce entidades, migraciones PostgreSQL, una API Flask documentada con Swagger y un panel React.

## Entregables

| Entrega | Material |
|---|---|
| 1 · Dataset y arquitectura | [Procedencia](semana5_entregable1/01-dataset-y-procedencia.md), [modelo relacional](semana5_entregable1/03-modelo-relacional.md), [diccionario](semana5_entregable1/04-diccionario-de-datos.md) y [arquitectura](semana5_entregable1/06-arquitectura.md). |
| 2 · Implementación | [Backend Flask](backend/), [frontend React](frontend/) y [migraciones SQL](backend/migrations/). |
| 3 · Pruebas | [Diseño, ejecución y resultados](semana5_entregable3/01-plan-de-pruebas.md). |

## Cómo ejecutar

Requiere Python 3.10 o posterior, Node.js 20.19+ o 22.12+ y PostgreSQL. Con Docker Compose, el servicio PostgreSQL 17 usa el puerto local 5434 y mantiene sus datos en un volumen.

En macOS o Linux, abre Docker Desktop y ejecuta `./iniciar.sh` desde la raíz del proyecto. Mantén esa terminal abierta mientras uses el panel.

Si prefieres ejecutar los pasos por separado:

```bash
docker compose up -d --wait
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m flask --app backend.app db-upgrade
python -m flask --app backend.app seed
npm --prefix frontend ci
npm --prefix frontend run build
python -m flask --app backend.app run --port 5050
```

En Windows, el equivalente de `source .venv/bin/activate` en PowerShell es `.venv\Scripts\Activate.ps1`. Para usar una instancia propia, configura `DATABASE_URL` con un DSN de PostgreSQL antes de ejecutar los comandos Flask. La configuración local de Compose se resuelve a `postgresql://lotus:lotus@127.0.0.1:5434/lotus`.

- Panel en [localhost:5050](http://127.0.0.1:5050/).
- Swagger UI en [localhost:5050/docs](http://127.0.0.1:5050/docs). Los archivos de Swagger UI se cargan desde jsDelivr. La especificación JSON se sirve en [localhost:5050/openapi.json](http://127.0.0.1:5050/openapi.json).
- Para editar React con recarga automática, conserva Flask en el puerto 5050 y ejecuta `npm --prefix frontend run dev`.

## Migraciones y carga

`db-upgrade` aplica los archivos SQL pendientes en orden y registra cada versión en `schema_migrations`. PostgreSQL ejecuta el lote en una transacción y coordina ejecuciones simultáneas con un bloqueo. Para cambiar el esquema, agrega un archivo con el siguiente prefijo numérico y vuelve a ejecutar el comando. Las versiones aplicadas se conservan como historial.

`seed` carga los nueve CSV en una transacción y registra la importación completada. Interpreta las fechas de nacimiento de clientes en formato ISO o día/mes/año y envía fechas tipadas a PostgreSQL. Las ejecuciones posteriores informan que el dataset ya está cargado y preservan las ediciones del CRUD.

## Demostración

En el panel, abre **Ciudades**, crea un registro con un ID entero libre y un nombre nuevo, búscalo, edítalo y elimínalo. En **Devoluciones** se muestra el vínculo con pedidos. En **Detalles de pedido** se muestran los importes calculados. Swagger permite probar las mismas operaciones sobre las doce entidades.

## Repositorio local

El archivo `lotus-retail.bundle` transporta el historial de la rama `main`. Para crear una copia de trabajo estándar con el historial:

```bash
git clone -b main lotus-retail.bundle lotus-retail
```
