"""Contrato OpenAPI para cada colección y registro."""
from .business import ID_PATTERN, MAX_INTEGER
from .model import ENTITIES, minimum, representation


def property_schema(name, field):
    spec = representation(field)
    schema = {"type": spec.kind}
    if spec.kind == "date":
        schema.update(type="string", format="date")
    elif spec.kind == "string":
        schema.update(maxLength=spec.limit, minLength=1)
        if name.endswith("_id"):
            schema["pattern"] = f"^{ID_PATTERN}$"
    elif spec.kind == "integer":
        schema.update(minimum=minimum(name), maximum=MAX_INTEGER)
    elif spec.kind == "number":
        schema.update(minimum=0, maximum=100 if name == "discount_pct" else 999999999999.99,
                      multipleOf=10 ** -spec.limit)
    if field.nullable:
        schema["nullable"] = True
    if field.ref:
        schema.update(description=f"Referencia a {ENTITIES[field.ref].label}.", **{"x-resource": field.ref})
    return schema


def json_content(schema):
    return {"application/json": {"schema": schema}}


def response(description, schema=None):
    result = {"description": description}
    if schema:
        result["content"] = json_content(schema)
    return result


def ref(name):
    return {"$ref": f"#/components/schemas/{name}"}


def specification():
    paths = {"/api/entidades": {"get": {
        "tags": ["Metadatos"],
        "summary": "Listar entidades y claves primarias",
        "responses": {"200": response("Entidades del panel.", {
            "type": "array",
            "items": {"type": "object", "properties": {
                name: {"type": "string"} for name in ("resource", "label", "group", "pk")
            }},
        })},
    }}}
    schemas = {"Error": {"type": "object", "required": ["error"], "properties": {"error": {"type": "string"}}}}
    groups = ["Fuertes", "Débiles", "Asociativas"]
    bad = response("Datos inválidos.", ref("Error"))
    missing = response("Registro no encontrado.", ref("Error"))
    conflict = response("Conflicto de unicidad o integridad referencial.", ref("Error"))
    for name, entity in ENTITIES.items():
        base = f"/api/{name}"
        tag = [entity.group]
        props = {key: property_schema(key, field) for key, field in entity.fields.items()}
        schemas[f"{name}Create"] = {
            "type": "object", "properties": props, "additionalProperties": False,
            "required": [key for key, field in entity.fields.items() if not field.nullable],
        }
        schemas[f"{name}Patch"] = {
            "type": "object", "additionalProperties": False, "minProperties": 1,
            "properties": {field: schema for field, schema in props.items() if field != entity.pk},
        }
        derived = {}
        for field in entity.derived:
            if field == "order_date":
                derived[field] = {"type": "string", "format": "date"}
            else:
                derived[field] = {"type": "integer" if name == "fechas" else "number"}
        schemas[name] = {"type": "object", "properties": {**props, **derived}}
        envelope = {"type": "object", "properties": {
            "items": {"type": "array", "items": ref(name)},
            **{field: {"type": "integer"} for field in ("total", "limit", "offset")},
        }}
        paths[base] = {
            "get": {"tags": tag, "summary": f"Listar · {entity.label}", "parameters": [
                {"in": "query", "name": "q", "schema": {"type": "string", "maxLength": 120}},
                {"in": "query", "name": "limit", "schema": {
                    "type": "integer", "minimum": 1, "maximum": 100, "default": 20}},
                {"in": "query", "name": "offset", "schema": {
                    "type": "integer", "minimum": 0, "maximum": MAX_INTEGER, "default": 0}},
            ], "responses": {"200": response("Página de resultados.", envelope), "400": bad}},
            "post": {"tags": tag, "summary": f"Crear · {entity.label}",
                     "requestBody": {"required": True, "content": json_content(ref(f"{name}Create"))},
                     "responses": {"201": response("Registro creado.", ref(name)), "400": bad, "409": conflict}},
        }
        paths[f"{base}/{{id}}"] = {
            "parameters": [{"in": "path", "name": "id", "required": True, "schema": props[entity.pk]}],
            "get": {"tags": tag, "summary": f"Consultar · {entity.label}",
                    "responses": {"200": response("Registro.", ref(name)), "400": bad, "404": missing}},
            "patch": {"tags": tag, "summary": f"Editar · {entity.label}",
                      "requestBody": {"required": True, "content": json_content(ref(f"{name}Patch"))},
                      "responses": {"200": response("Registro actualizado.", ref(name)),
                                    "400": bad, "404": missing, "409": conflict}},
            "delete": {"tags": tag, "summary": f"Eliminar · {entity.label}",
                       "responses": {"204": response("Registro eliminado."),
                                     "400": bad, "404": missing, "409": conflict}},
        }
    return {
        "openapi": "3.0.3",
        "info": {"title": "Lotus Retail API", "version": "1.0.0",
                 "description": "CRUD de las doce entidades del modelo normalizado. PATCH modifica los campos enviados."},
        "tags": [{"name": group} for group in [*groups, "Metadatos"]],
        "paths": paths,
        "components": {"schemas": schemas},
    }
