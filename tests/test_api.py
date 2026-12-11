import unittest
from unittest.mock import patch

from backend.app import create_app
from backend.model import ENTITIES


class ApiContractTests(unittest.TestCase):
    def setUp(self):
        self.client = create_app({"TESTING": True}).test_client()

    def test_openapi_exposes_crud_for_every_entity(self):
        document = self.client.get("/openapi.json").get_json()
        resources = self.client.get("/api/entidades").get_json()
        self.assertEqual({item["resource"] for item in resources}, set(ENTITIES))
        for resource, entity in ENTITIES.items():
            with self.subTest(resource=resource):
                self.assertEqual(set(document["paths"][f"/api/{resource}"]), {"get", "post"})
                item = document["paths"][f"/api/{resource}/{{id}}"]
                self.assertEqual(set(item), {"get", "patch", "delete", "parameters"})
                schema = document["components"]["schemas"][f"{resource}Patch"]
                self.assertNotIn(entity.pk, schema["properties"])

    def test_swagger_uses_the_served_contract(self):
        response = self.client.get("/docs")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"swagger-ui-bundle.js", response.data)
        self.assertIn(b"/openapi.json", response.data)

    def test_unknown_resource_returns_json_error(self):
        response = self.client.get("/api/inexistente")
        self.assertEqual(response.status_code, 404)
        self.assertIn("error", response.get_json())

    def test_patch_dispatches_typed_identifier_and_payload(self):
        with patch("backend.app.connect"), patch("backend.app.Service") as manager:
            manager.return_value.key.return_value = 7
            manager.return_value.write.return_value = {"city_id": 7, "region": "Nueva"}
            response = self.client.patch("/api/ciudades/7", json={"region": "Nueva"})
        manager.return_value.write.assert_called_once_with("update", 7, {"region": "Nueva"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["region"], "Nueva")
