"""Conexión PostgreSQL y persistencia de registros."""
from datetime import date
from decimal import Decimal

import psycopg
from psycopg.rows import dict_row

from .model import ENTITIES


def connect(url):
    return psycopg.connect(url, autocommit=True, row_factory=dict_row)


class Repository:
    def __init__(self, db, resource):
        self.db = db
        self.resource = resource
        self.entity = ENTITIES[resource]
        self.source = f"v_{resource}" if self.entity.derived else resource

    def record(self, row):
        if row is None:
            return None
        return {
            name: value.isoformat() if isinstance(value, date)
            else float(value) if isinstance(value, Decimal)
            else value
            for name, value in row.items()
        }

    def list(self, query, limit, offset):
        where = ""
        params = ()
        if query:
            checks = [f"strpos(lower(CAST({name} AS TEXT)), lower(%s)) > 0" for name in self.entity.fields]
            where = " WHERE " + " OR ".join(checks)
            params = (query,) * len(checks)
        total = self.db.execute(f"SELECT COUNT(*) AS total FROM {self.resource}{where}", params).fetchone()["total"]
        rows = self.db.execute(
            f"SELECT * FROM {self.source}{where} ORDER BY {self.entity.pk} LIMIT %s OFFSET %s",
            (*params, limit, offset),
        )
        return {"items": [self.record(row) for row in rows], "total": total, "limit": limit, "offset": offset}

    def get(self, key):
        row = self.db.execute(
            f"SELECT * FROM {self.source} WHERE {self.entity.pk} = %s", (key,)
        ).fetchone()
        return self.record(row)

    def lock(self, key):
        return self.db.execute(
            f"SELECT 1 FROM {self.resource} WHERE {self.entity.pk} = %s FOR UPDATE", (key,)
        ).fetchone() is not None

    def insert(self, values):
        fields = [name for name in self.entity.fields if name in values]
        placeholders = ", ".join("%s" for name in fields)
        self.db.execute(
            f"INSERT INTO {self.resource} ({', '.join(fields)}) VALUES ({placeholders})",
            tuple(values[name] for name in fields),
        )

    def update(self, key, values):
        fields = [name for name in self.entity.fields if name in values and name != self.entity.pk]
        assignments = ", ".join(f"{name} = %s" for name in fields)
        cursor = self.db.execute(
            f"UPDATE {self.resource} SET {assignments} WHERE {self.entity.pk} = %s",
            (*[values[name] for name in fields], key),
        )
        return cursor.rowcount > 0

    def delete(self, key):
        cursor = self.db.execute(f"DELETE FROM {self.resource} WHERE {self.entity.pk} = %s", (key,))
        return cursor.rowcount > 0
