"""Pruebas de integración, con esquema temporal y PostgreSQL real."""
import os
import unittest
from uuid import uuid4

from psycopg import sql
from psycopg.conninfo import make_conninfo

from backend.app import create_app
from backend.data import connect
from backend.migrate import upgrade
from backend.model import ENTITIES
from backend.seed import load

TEST_URL = os.getenv("TEST_DATABASE_URL")

COUNTS = {
    "ciudades": 13, "categorias": 2, "fechas": 1096, "distritos": 15, "subcategorias": 15,
    "clientes": 3000, "productos": 345, "tiendas": 15, "empleados": 216,
    "pedidos": 12000, "detalles": 25099, "devoluciones": 1056,
}


@unittest.skipUnless(TEST_URL, "Define TEST_DATABASE_URL para ejecutar PostgreSQL.")
class PostgresTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        schema = "lotus_test_" + uuid4().hex
        admin = connect(TEST_URL)
        cls.addClassCleanup(admin.close)
        admin.execute(sql.SQL("CREATE SCHEMA {}").format(sql.Identifier(schema)))
        cls.addClassCleanup(admin.execute, sql.SQL("DROP SCHEMA {} CASCADE").format(sql.Identifier(schema)))
        url = make_conninfo(TEST_URL, options=f"-c search_path={schema}")
        cls.db = connect(url)
        cls.addClassCleanup(cls.db.close)
        cls.applied = upgrade(cls.db)
        cls.loaded = load(cls.db)
        cls.client = create_app({"TESTING": True, "DATABASE_URL": url}).test_client()

    def test_01_migrations_and_seed_are_repeatable(self):
        self.assertEqual(self.applied, ["001_modelo", "002_vistas"])
        self.assertEqual(upgrade(self.db), [])
        self.assertTrue(self.loaded)
        self.assertFalse(load(self.db))
        for resource, count in COUNTS.items():
            with self.subTest(resource=resource):
                self.assertEqual(self.client.get(f"/api/{resource}?limit=1").get_json()["total"], count)

    def test_02_crud_for_every_entity(self):
        updates = {
            "ciudades": {"city_name": "Ciudad QA", "region": "Región QA"},
            "categorias": {"category_name": "Categoría QA"},
            "fechas": {"date_id": 20300101, "full_date": "2030-01-01"},
            "distritos": {"district_name": "Distrito QA"},
            "subcategorias": {"subcategory_name": "Subcategoría QA"},
        }
        mutable = {
            "ciudades": "region", "categorias": "category_name", "fechas": "is_ramadan",
            "distritos": "district_name", "subcategorias": "subcategory_name", "clientes": "full_name",
            "productos": "product_name", "tiendas": "store_name", "empleados": "role",
            "pedidos": "order_status", "detalles": "quantity", "devoluciones": "return_status",
        }
        for resource, entity in ENTITIES.items():
            with self.subTest(resource=resource):
                url = f"/api/{resource}"
                record = self.client.get(f"{url}?limit=1").get_json()["items"][0]
                key = 9000 if type(record[entity.pk]) is int else "QA_NEW"
                body = {name: record[name] for name in entity.fields}
                body.update({entity.pk: key, **updates.get(resource, {})})
                if resource == "devoluciones":
                    order = self.db.execute("""
                        SELECT order_id FROM pedidos p WHERE NOT EXISTS
                        (SELECT 1 FROM devoluciones d WHERE d.order_id = p.order_id) LIMIT 1
                    """).fetchone()
                    body.update(order)
                key = body[entity.pk]
                created = self.client.post(url, json=body)
                self.assertEqual(created.status_code, 201, created.get_json())
                item_url = f"{url}/{key}"
                self.assertEqual(self.client.get(item_url).get_json()[entity.pk], key)
                field = mutable[resource]
                value = 2 if field == "quantity" else True if field == "is_ramadan" else "Cambio QA"
                updated = self.client.patch(item_url, json={field: value})
                self.assertEqual(updated.status_code, 200, updated.get_json())
                self.assertEqual(updated.get_json()[field], value)
                self.assertEqual(self.client.delete(item_url).status_code, 204)
                self.assertEqual(self.client.get(item_url).status_code, 404)

    def test_03_integrity_search_and_derived_totals(self):
        districts = self.client.get("/api/distritos?limit=1").get_json()["items"]
        city_id = districts[0]["city_id"]
        self.assertEqual(self.client.delete(f"/api/ciudades/{city_id}").status_code, 409)
        self.assertEqual(self.client.post("/api/distritos", json={
            "district_id": 9000, "district_name": "QA", "city_id": 9000,
        }).status_code, 409)
        first_return = self.client.get("/api/devoluciones?limit=1").get_json()["items"][0]
        self.assertEqual(self.client.post("/api/devoluciones", json={
            **first_return, "return_id": "QA_DUPLICATE",
        }).status_code, 409)
        orders = self.client.get("/api/pedidos?q=ord0003830").get_json()
        self.assertEqual(orders["total"], 1)
        self.assertEqual(orders["items"][0]["total_revenue"], 840)
        self.assertEqual(orders["items"][0]["total_cost"], 460)
