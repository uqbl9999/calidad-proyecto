from contextlib import nullcontext
import unittest
from unittest.mock import Mock

from psycopg.errors import ForeignKeyViolation, UniqueViolation

from backend.business import BusinessError, Service, page_parameters, validate
from backend.model import ENTITIES


class ValidationTests(unittest.TestCase):
    def test_valid_city_is_normalized(self):
        values = validate(ENTITIES["ciudades"], {"city_id": 70, "city_name": " Lima ", "region": "Lima"}, True)
        self.assertEqual(values["city_name"], "Lima")

    def test_malformed_payloads_are_rejected(self):
        for payload in (None, [], {}, {"unknown": "v"}, {"city_id": 2}):
            with self.subTest(payload=payload), self.assertRaises(BusinessError):
                validate(ENTITIES["ciudades"], payload, True)

    def test_primary_key_cannot_change(self):
        with self.assertRaisesRegex(BusinessError, "inmutable"):
            validate(ENTITIES["ciudades"], {"city_id": 50}, False)

    def test_invalid_date_boolean_integer_and_identifier(self):
        cases = [
            ("fechas", {"full_date": "2023-02-29"}),
            ("fechas", {"full_date": "20240229"}),
            ("fechas", {"is_ramadan": 1}),
            ("detalles", {"quantity": True}),
            ("detalles", {"quantity": 0}),
            ("productos", {"stock_qty": -1}),
            ("detalles", {"product_id": "a/b"}),
            ("clientes", {"full_name": "x\x00y"}),
            ("pedidos", {"customer_id": None}),
        ]
        for resource, values in cases:
            with self.subTest(values=values), self.assertRaises(BusinessError):
                validate(ENTITIES[resource], values, False)

    def test_nullable_employee_and_valid_boundary(self):
        self.assertEqual(validate(ENTITIES["pedidos"], {"employee_id": None}, False), {"employee_id": None})
        self.assertEqual(validate(ENTITIES["detalles"], {"discount_pct": 100}, False), {"discount_pct": 100})
        self.assertEqual(validate(ENTITIES["productos"], {"stock_qty": 0}, False), {"stock_qty": 0})

    def test_decimal_precision_and_bounds(self):
        for field, value in (("discount_pct", 100.01), ("discount_pct", 0.00001),
                             ("unit_price", 10.123), ("unit_cost", -1), ("unit_cost", float("nan"))):
            with self.subTest(field=field, value=value), self.assertRaises(BusinessError):
                validate(ENTITIES["detalles"], {field: value}, False)

    def test_pagination_limits(self):
        self.assertEqual(page_parameters(" Lotus ", "100", "0"), ("Lotus", 100, 0))
        for query, limit, offset in (("", "0", "0"), ("", "101", "0"), ("", "x", "0"),
                                     ("", "20", "-1"), ("a" * 121, "20", "0")):
            with self.subTest(query=query, limit=limit, offset=offset), self.assertRaises(BusinessError):
                page_parameters(query, limit, offset)


class ServiceTests(unittest.TestCase):
    def service(self, resource):
        repository = Mock()
        repository.entity = ENTITIES[resource]
        repository.db.transaction.return_value = nullcontext()
        return Service(repository)

    def test_date_id_must_match_date(self):
        service = self.service("fechas")
        values = {"date_id": 20240228, "full_date": "2024-02-29", "is_ramadan": False}
        with self.assertRaisesRegex(BusinessError, "AAAAMMDD"):
            service.write("create", payload=values)
        service.repository.insert.assert_not_called()

    def test_partial_update_validates_merged_customer(self):
        service = self.service("clientes")
        service.repository.get.return_value = {"birth_date": "2001-01-01", "registration_date": "2020-01-01"}
        with self.assertRaisesRegex(BusinessError, "nacimiento"):
            service.write("update", "CUS01", {"registration_date": "2000-01-01"})
        service.repository.update.assert_not_called()

    def test_missing_record_returns_404(self):
        service = self.service("ciudades")
        service.repository.get.return_value = None
        with self.assertRaises(BusinessError) as failure:
            service.get(999)
        self.assertEqual(failure.exception.status, 404)

    def test_integrity_failures_are_conflicts(self):
        service = self.service("ciudades")
        service.repository.insert.side_effect = UniqueViolation()
        with self.assertRaises(BusinessError) as failure:
            service.write("create", payload={"city_id": 70, "city_name": "Lima", "region": "Lima"})
        self.assertEqual(failure.exception.status, 409)
        service.repository.delete.side_effect = ForeignKeyViolation()
        with self.assertRaisesRegex(BusinessError, "dependencias") as failure:
            service.write("delete", 70)
        self.assertEqual(failure.exception.status, 409)
