"""Entrada HTTP y comandos de administración de Lotus Retail."""
import os
from pathlib import Path

import click
from flask import Flask, g, jsonify, request, send_from_directory
from psycopg import OperationalError

from .business import BusinessError, Service, page_parameters
from .data import Repository, connect
from .migrate import upgrade
from .model import ENTITIES
from .openapi import specification
from .seed import load

FRONTEND = Path(__file__).resolve().parents[1] / "frontend" / "dist"


def create_app(config=None):
    app = Flask(__name__, static_folder=None)
    app.config["DATABASE_URL"] = os.getenv(
        "DATABASE_URL", "postgresql://lotus:lotus@127.0.0.1:5434/lotus"
    )
    app.config.update(config or {})
    app.json.sort_keys = False

    def database():
        if "db" not in g:
            g.db = connect(app.config["DATABASE_URL"])
        return g.db

    def service(resource):
        if resource not in ENTITIES:
            raise BusinessError("Entidad no encontrada.", 404)
        return Service(Repository(database(), resource))

    @app.teardown_appcontext
    def close_database(_error):
        db = g.pop("db", None)
        if db is not None:
            db.close()

    @app.errorhandler(BusinessError)
    def business_error(error):
        return jsonify(error=str(error)), error.status

    @app.errorhandler(OperationalError)
    def database_error(error):
        app.logger.error("Error de conexión a PostgreSQL: %s", type(error).__name__)
        return jsonify(error="PostgreSQL no está disponible."), 503

    @app.get("/api/entidades")
    def entities():
        return jsonify([
            {"resource": resource, "label": entity.label, "group": entity.group, "pk": entity.pk}
            for resource, entity in ENTITIES.items()
        ])

    @app.route("/api/<resource>", methods=["GET", "POST"])
    def collection(resource):
        manager = service(resource)
        if request.method == "POST":
            return jsonify(manager.write("create", payload=request.get_json(silent=True))), 201
        parameters = page_parameters(request.args.get("q", ""), request.args.get("limit", "20"),
                                     request.args.get("offset", "0"))
        return jsonify(manager.repository.list(*parameters))

    @app.route("/api/<resource>/<record_id>", methods=["GET", "PATCH", "DELETE"])
    def record(resource, record_id):
        manager = service(resource)
        key = manager.key(record_id)
        if request.method == "PATCH":
            return jsonify(manager.write("update", key, request.get_json(silent=True)))
        if request.method == "DELETE":
            manager.write("delete", key)
            return "", 204
        return jsonify(manager.get(key))

    @app.get("/openapi.json")
    def openapi():
        return jsonify(specification())

    @app.get("/docs")
    def docs():
        return """<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>Swagger · Lotus Retail</title>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/swagger-ui-dist@5.31.0/swagger-ui.css">
</head><body><div id="swagger-ui"></div>
<noscript>Swagger UI requiere JavaScript.</noscript>
<p><a href="/openapi.json">Descargar contrato OpenAPI</a></p>
<script src="https://cdn.jsdelivr.net/npm/swagger-ui-dist@5.31.0/swagger-ui-bundle.js"></script>
<script>if (window.SwaggerUIBundle) SwaggerUIBundle({url: '/openapi.json', dom_id: '#swagger-ui', deepLinking: true});</script>
</body></html>"""

    @app.get("/")
    def frontend():
        if not (FRONTEND / "index.html").is_file():
            return "Compila el panel con npm run build en frontend/. Swagger está en /docs.", 503
        return send_from_directory(FRONTEND, "index.html")

    @app.get("/assets/<path:name>")
    def assets(name):
        return send_from_directory(FRONTEND / "assets", name)

    @app.cli.command("db-upgrade")
    def db_upgrade():
        applied = upgrade(database())
        click.echo("Aplicadas: " + ", ".join(applied) if applied else "Esquema actualizado.")

    @app.cli.command("seed")
    def seed():
        click.echo("Dataset cargado." if load(database()) else "El dataset ya fue cargado.")

    return app
