"""Blueprints activos del backend Flask de CENTS."""

from app.routers import auth, categorias, consejos, gastos, ingresos, inversiones, presupuestos, usuario

__all__ = [
    "auth",
    "categorias",
    "consejos",
    "gastos",
    "ingresos",
    "inversiones",
    "presupuestos",
    "usuario",
]
