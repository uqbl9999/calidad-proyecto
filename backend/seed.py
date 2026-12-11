"""Carga inicial transaccional desde los nueve CSV de Lotus Retail."""
import csv
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path

from .data import Repository

from .model import ENTITIES, representation

DATASET = Path(__file__).resolve().parents[1] / "dataset_lotus_retail"


def rows(dataset, name):
    with (dataset / f"{name}.csv").open(encoding="utf-8-sig", newline="") as source:
        yield from csv.DictReader(source)


def load(db, dataset=DATASET):
    def insert(resource, row):
        converted = {}
        for name, field in ENTITIES[resource].fields.items():
            value = row.get(name)
            kind = representation(field).kind
            if field.nullable and value in ("", None):
                value = None
            elif kind == "boolean":
                value = bool(int(value))
            elif kind == "integer":
                value = int(value)
            elif kind == "number":
                value = Decimal(value)
            elif kind == "date":
                if resource == "clientes" and name == "birth_date" and "/" in value:
                    value = datetime.strptime(value, "%d/%m/%Y").date()
                else:
                    value = date.fromisoformat(value)
            converted[name] = value
        Repository(db, resource).insert(converted)

    with db.transaction():
        db.execute("LOCK TABLE importaciones IN EXCLUSIVE MODE")
        if db.execute("SELECT 1 FROM importaciones WHERE nombre = 'lotus-retail'").fetchone():
            return False
        for row in rows(dataset, "dim_date"):
            insert("fechas", row)
        customers = list(rows(dataset, "dim_customers"))
        stores = list(rows(dataset, "dim_stores"))
        products = list(rows(dataset, "dim_products"))
        city_ids = {}
        for city_id, (city, region) in enumerate(sorted({(r["city"], r["region"]) for r in customers + stores}), 1):
            insert("ciudades", dict(city_id=city_id, city_name=city, region=region))
            city_ids[city] = city_id
        district_ids = {}
        for district_id, (city, district) in enumerate(sorted({(r["city"], r["district"]) for r in stores}), 1):
            insert("distritos", dict(district_id=district_id, district_name=district, city_id=city_ids[city]))
            district_ids[city, district] = district_id
        category_ids = {}
        for category_id, category in enumerate(sorted({r["category"] for r in products}), 1):
            insert("categorias", dict(category_id=category_id, category_name=category))
            category_ids[category] = category_id
        subcategory_ids = {}
        for subcategory_id, (subcategory, category) in enumerate(
            sorted({(r["subcategory"], r["category"]) for r in products}), 1
        ):
            insert("subcategorias", dict(
                subcategory_id=subcategory_id, subcategory_name=subcategory, category_id=category_ids[category]
            ))
            subcategory_ids[subcategory] = subcategory_id
        seen = {}
        for row in customers:
            key = row["customer_id"]
            if key in seen:
                if seen[key] != row:
                    raise ValueError(f"Cliente duplicado con datos distintos: {key}")
                continue
            seen[key] = row
            insert("clientes", {**row, "city_id": city_ids[row["city"]]})
        for row in products:
            parts = [part.strip() for part in row["product_name_raw"].split("|")]
            name, color, size = parts if len(parts) == 3 and all(parts) else (row["product_name_raw"], None, None)
            insert("productos", {**row, "product_name": name, "color": color, "size": size,
                                 "subcategory_id": subcategory_ids[row["subcategory"]]})
        for row in stores:
            insert("tiendas", {**row, "district_id": district_ids[row["city"], row["district"]]})
        for row in rows(dataset, "dim_employees"):
            insert("empleados", row)
        for partition in ("fact_orders_2022_2023", "fact_orders_2024"):
            for row in rows(dataset, partition):
                insert("pedidos", row)
        for row in rows(dataset, "fact_order_details"):
            insert("detalles", row)
        for row in rows(dataset, "fact_returns"):
            insert("devoluciones", {**row, "return_date_id": row["return_date"].replace("-", "")})
        db.execute("INSERT INTO importaciones VALUES ('lotus-retail')")
    return True
