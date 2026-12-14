"""
CENTS - Configuración general del backend Flask.

La conexión con SQLite está preparada sobre `app/db/schema.sql`, desactivada
por defecto (`conectar_bd = False`) para operar en memoria hasta conectar la BD.
"""

import os
from dataclasses import dataclass

DIRECTORIO_RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RUTA_BD_DEFECTO = os.path.join(DIRECTORIO_RAIZ, "cents.db")


@dataclass(frozen=True)
class ConfiguracionApp:
    titulo: str = "CENTS API"
    descripcion: str = "API del sistema financiero personal CENTS (Flask, esquema SQLite listo para conectar)"
    version: str = "2.1.0"
    prefijo_api: str = "/api"
    ruta_bd: str = os.environ.get("CENTS_DB_PATH", RUTA_BD_DEFECTO)
    conectar_bd: bool = False
    secreto_tokens: str = os.environ.get(
        "CENTS_SECRET_KEY",
        "cents-clave-local-desarrollo-cambiar-en-produccion",
    )
    duracion_token_segundos: int = 60 * 60 * 24  # 24 horas
    permitir_modo_demo_sin_token: bool = False
    host: str = "127.0.0.1"
    puerto: int = 8000


config = ConfiguracionApp()
