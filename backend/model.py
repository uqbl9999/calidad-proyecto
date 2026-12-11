"""Metadatos del modelo normalizado compartidos por datos, negocio y OpenAPI."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Field:
    kind: str = "string"
    limit: int = 60
    ref: str = ""
    nullable: bool = False


@dataclass(frozen=True)
class Entity:
    label: str
    group: str
    pk: str
    fields: dict
    unique: tuple = ()
    derived: tuple = ()


def text(limit=60, nullable=False):
    return Field(limit=limit, nullable=nullable)


def foreign(resource, nullable=False):
    return Field(ref=resource, nullable=nullable)


integer = Field("integer")
date = Field("date")
boolean = Field("boolean")
money = Field("number", 2)
percent = Field("number", 4)

ENTITIES = {
    "ciudades": Entity("Ciudades", "Fuertes", "city_id", {
        "city_id": integer, "city_name": text(), "region": text(),
    }, (("city_name",),)),
    "categorias": Entity("Categorías", "Fuertes", "category_id", {
        "category_id": integer, "category_name": text(),
    }, (("category_name",),)),
    "fechas": Entity("Fechas", "Fuertes", "date_id", {
        "date_id": integer, "full_date": date, "is_ramadan": boolean,
    }, (("full_date",),), ("year", "month", "day", "quarter")),
    "distritos": Entity("Distritos", "Débiles", "district_id", {
        "district_id": integer, "district_name": text(), "city_id": foreign("ciudades"),
    }, (("city_id", "district_name"),)),
    "subcategorias": Entity("Subcategorías", "Débiles", "subcategory_id", {
        "subcategory_id": integer, "subcategory_name": text(), "category_id": foreign("categorias"),
    }, (("subcategory_name",),)),
    "clientes": Entity("Clientes", "Fuertes", "customer_id", {
        "customer_id": text(20), "full_name": text(120), "gender": text(30),
        "birth_date": date, "phone": text(40), "email": text(160, nullable=True),
        "city_id": foreign("ciudades"), "loyalty_tier": text(30), "registration_date": date,
    }),
    "productos": Entity("Productos", "Fuertes", "product_id", {
        "product_id": text(20), "product_name": text(120), "color": text(nullable=True),
        "size": text(nullable=True), "subcategory_id": foreign("subcategorias"), "brand": text(80),
        "unit_price": money, "unit_cost": money, "stock_qty": integer, "is_active": boolean,
    }),
    "tiendas": Entity("Tiendas", "Fuertes", "store_id", {
        "store_id": integer, "store_name": text(120), "district_id": foreign("distritos"),
        "opening_year": integer, "size_sqm": money, "store_type": text(40),
    }),
    "empleados": Entity("Empleados", "Fuertes", "employee_id", {
        "employee_id": text(20), "first_name": text(), "last_name": text(), "gender": text(30),
        "role": text(), "store_id": foreign("tiendas"), "hire_date": date, "monthly_salary_egp": money,
    }),
    "pedidos": Entity("Pedidos", "Fuertes", "order_id", {
        "order_id": text(20), "date_id": foreign("fechas"), "customer_id": foreign("clientes"),
        "store_id": foreign("tiendas"), "employee_id": foreign("empleados", nullable=True),
        "payment_method": text(40), "order_status": text(30),
    }, derived=("order_date", "total_revenue", "total_cost")),
    "detalles": Entity("Detalles de pedido", "Asociativas", "detail_id", {
        "detail_id": text(20), "order_id": foreign("pedidos"), "product_id": foreign("productos"),
        "quantity": integer, "unit_price": money, "discount_pct": percent, "unit_cost": money,
    }, derived=("selling_price", "line_total_revenue", "line_total_cost")),
    "devoluciones": Entity("Devoluciones", "Débiles", "return_id", {
        "return_id": text(20), "order_id": foreign("pedidos"),
        "return_date_id": foreign("fechas"), "return_reason": text(),
        "return_amount": money, "refund_method": text(40), "return_status": text(30),
    }, (("order_id",),)),
}


def representation(field):
    if field.ref:
        target = ENTITIES[field.ref]
        return target.fields[target.pk]
    return field


def minimum(name):
    return 0 if name == "stock_qty" else 1
