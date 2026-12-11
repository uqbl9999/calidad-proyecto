from contextlib import nullcontext
from datetime import date
from decimal import Decimal
import unittest
from unittest.mock import Mock

from backend.data import Repository
from backend.seed import DATASET, load, rows


class RepositoryTests(unittest.TestCase):
    def setUp(self):
        self.db = Mock()
        self.repo = Repository(self.db, "ciudades")

    def test_search_is_literal_and_parameterized(self):
        self.db.execute.return_value.fetchone.return_value = {"total": 0}
        self.db.execute.side_effect = [self.db.execute.return_value, iter([])]
        query = "Lima_100%"
        result = self.repo.list(query, 10, 20)
        count, page = self.db.execute.call_args_list
        self.assertNotIn(query, count.args[0])
        self.assertNotIn(query, page.args[0])
        self.assertEqual(count.args[1], (query, query, query))
        self.assertEqual(page.args[1][-2:], (10, 20))
        self.assertEqual(result, {"items": [], "total": 0, "limit": 10, "offset": 20})

    def test_insert_and_update_bind_values(self):
        self.repo.insert({"city_id": 70, "city_name": "O'Higgins", "region": "Central"})
        sql, args = self.db.execute.call_args.args
        self.assertEqual(sql, "INSERT INTO ciudades (city_id, city_name, region) VALUES (%s, %s, %s)")
        self.assertEqual(args, (70, "O'Higgins", "Central"))
        self.db.execute.return_value.rowcount = 1
        self.assertTrue(self.repo.update(70, {"region": "Nueva"}))
        self.assertEqual(self.db.execute.call_args.args[1], ("Nueva", 70))

    def test_derived_view_and_json_value_types(self):
        repo = Repository(self.db, "pedidos")
        self.db.execute.return_value.fetchone.return_value = {
            "order_id": "ORD1", "order_date": date(2024, 1, 1), "total_revenue": Decimal("120.50"),
        }
        self.assertEqual(repo.get("ORD1"), {"order_id": "ORD1", "order_date": "2024-01-01", "total_revenue": 120.5})
        self.assertIn("FROM v_pedidos", self.db.execute.call_args.args[0])

    def test_missing_delete_uses_row_count(self):
        self.db.execute.return_value.rowcount = 0
        self.assertFalse(self.repo.delete(999))

    def test_csv_read_preserves_identifiers_and_empty_values(self):
        customer = next(rows(DATASET, "dim_customers"))
        self.assertEqual(customer["customer_id"], "CUS01518")
        self.assertTrue(customer["phone"].startswith("0"))
        self.assertTrue(any(record["employee_id"] == "" for record in rows(DATASET, "fact_orders_2024")))

    def test_seed_imports_both_birth_date_formats_as_dates(self):
        self.db.transaction.return_value = nullcontext()
        self.db.execute.return_value.fetchone.return_value = None
        self.assertTrue(load(self.db))
        customer_birth_dates = [
            call.args[1][3] for call in self.db.execute.call_args_list
            if call.args[0].startswith("INSERT INTO clientes ")
        ]
        self.assertEqual(len(customer_birth_dates), 3000)
        self.assertTrue(all(type(value) is date for value in customer_birth_dates))
        self.assertIn(date(1989, 8, 17), customer_birth_dates)
