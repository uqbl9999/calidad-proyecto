"""Validación de entradas y coordinación de escrituras."""
import re
from psycopg import IntegrityError
from datetime import date
from decimal import Decimal, InvalidOperation

from .model import minimum, representation


class BusinessError(ValueError):
    def __init__(self, message, status=400):
        super().__init__(message)
        self.status = status


ID_PATTERN = r"[A-Za-z0-9][A-Za-z0-9_.-]*"
MAX_INTEGER = 2**53 - 1


def validate_field(name, field, value):
    if value is None and field.nullable:
        return None
    spec = representation(field)
    error = BusinessError(f"Valor inválido para {name}.")
    if spec.kind == "integer":
        if type(value) is not int or not minimum(name) <= value <= MAX_INTEGER:
            raise error
    elif spec.kind == "boolean":
        if type(value) is not bool:
            raise error
    elif spec.kind == "number":
        if type(value) not in (int, float):
            raise error
        number = Decimal(str(value))
        upper = 100 if name == "discount_pct" else Decimal("999999999999.99")
        if not number.is_finite() or not 0 <= number <= upper:
            raise error
        try:
            if number.quantize(Decimal(1).scaleb(-spec.limit)) != number:
                raise error
        except InvalidOperation:
            raise error from None
    elif spec.kind == "date":
        if not isinstance(value, str):
            raise error
        try:
            if date.fromisoformat(value).isoformat() != value:
                raise error
        except ValueError:
            raise error from None
    else:
        if not isinstance(value, str) or "\x00" in value or not 0 < len(value.strip()) <= spec.limit:
            raise error
        value = value.strip()
        if (name.endswith("_id") and not re.fullmatch(ID_PATTERN, value)):
            raise error
    return value


def validate(entity, payload, creating):
    if not isinstance(payload, dict) or not payload:
        raise BusinessError("Envía un objeto JSON con campos.")
    unknown = payload.keys() - entity.fields.keys()
    if unknown:
        raise BusinessError(f"Campos desconocidos: {', '.join(sorted(unknown))}.")
    if not creating and entity.pk in payload:
        raise BusinessError("La clave primaria es inmutable.")
    if creating:
        missing = [name for name, field in entity.fields.items() if name not in payload and not field.nullable]
        if missing:
            raise BusinessError(f"Campos obligatorios: {', '.join(missing)}.")
    return {name: validate_field(name, entity.fields[name], value) for name, value in payload.items()}


def page_parameters(query, limit, offset):
    try:
        limit, offset = int(limit), int(offset)
    except ValueError:
        raise BusinessError("limit y offset deben ser enteros.") from None
    if not 1 <= limit <= 100 or not 0 <= offset <= MAX_INTEGER or len(query) > 120 or "\x00" in query:
        raise BusinessError("Usa limit 1–100, offset válido y q de hasta 120 caracteres.")
    return query.strip(), limit, offset


class Service:
    def __init__(self, repository):
        self.repository = repository
        self.entity = repository.entity

    def key(self, raw):
        field = self.entity.fields[self.entity.pk]
        if field.kind == "integer":
            try:
                raw = int(raw)
            except ValueError:
                raise BusinessError("Identificador entero inválido.") from None
        return validate_field(self.entity.pk, field, raw)

    def get(self, key):
        record = self.repository.get(key)
        if record is None:
            raise BusinessError("Registro no encontrado.", 404)
        return record

    def check_rules(self, record):
        if self.entity.pk == "date_id":
            if record["date_id"] != int(record["full_date"].replace("-", "")):
                raise BusinessError("date_id debe coincidir con full_date en formato AAAAMMDD.")
        if self.entity.pk == "customer_id" and record["birth_date"] > record["registration_date"]:
            raise BusinessError("La fecha de nacimiento debe ser anterior o igual a la de registro.")

    def write(self, operation, key=None, payload=None):
        if operation != "delete":
            values = validate(self.entity, payload, creating=operation == "create")
        try:
            with self.repository.db.transaction():
                if operation == "delete":
                    if not self.repository.delete(key):
                        raise BusinessError("Registro no encontrado.", 404)
                    return None
                if operation == "create":
                    self.check_rules(values)
                    self.repository.insert(values)
                    key = values[self.entity.pk]
                else:
                    if not self.repository.lock(key):
                        raise BusinessError("Registro no encontrado.", 404)
                    self.check_rules({**self.get(key), **values})
                    self.repository.update(key, values)
                return self.get(key)
        except IntegrityError as error:
            code = error.sqlstate
            if code == "23505":
                message = "El identificador o valor único ya existe."
            elif code == "23503":
                message = ("El registro tiene dependencias." if operation == "delete"
                           else "Una de las referencias no existe.")
            else:
                message = "El registro incumple una restricción de integridad."
            raise BusinessError(message, 409) from error
