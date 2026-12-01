"""
CENTS - Backend API en FastAPI.

Opera en memoria sin conexión a base de datos ni acoplamiento al frontend.
"""

from fastapi import FastAPI

from app.core.config import config
from app.routers import (
    auth,
    categorias,
    configuracion,
    consejos,
    dashboard,
    gastos,
    ingresos,
    inversiones,
    presupuestos,
    usuario,
)

app = FastAPI(
    title=config.titulo,
    description=config.descripcion,
    version=config.version,
)

for router in (
    auth.router,
    usuario.router,
    configuracion.router,
    dashboard.router,
    gastos.router,
    ingresos.router,
    presupuestos.router,
    categorias.router,
    inversiones.router,
    consejos.router,
):
    app.include_router(router, prefix=config.prefijo_api)


@app.get("/", tags=["Estado"])
def inicio():
    return {
        "mensaje": "Bienvenido al Backend de CENTS",
        "estado": "Servidor funcionando correctamente",
        "documentacion": "/docs",
    }
