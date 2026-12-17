"""
CENTS - Configuración general del backend Flask + PostgreSQL.
"""

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class ConfiguracionApp:
    titulo: str = "CENTS API"
    descripcion: str = "API del sistema financiero personal CENTS (Flask + PostgreSQL)"
    version: str = "2.2.0"
    prefijo_api: str = "/api"
    db_host: str = os.environ.get("CENTS_DB_HOST", "localhost")
    db_port: int = int(os.environ.get("CENTS_DB_PORT", "5432"))
    db_name: str = os.environ.get("CENTS_DB_NAME", "Cents_DB")
    db_user: str = os.environ.get("CENTS_DB_USER", "postgres")
    db_password: str = os.environ.get("CENTS_DB_PASSWORD", "12345")
    secreto_tokens: str = os.environ.get(
        "CENTS_SECRET_KEY",
        "cents-clave-local-desarrollo-cambiar-en-produccion",
    )
    duracion_token_segundos: int = 60 * 60 * 24  # 24 horas
    permitir_modo_demo_sin_token: bool = False
    host: str = "127.0.0.1"
    puerto: int = 8000

    @property
    def dsn_postgres(self) -> str:
        return (
            f"host={self.db_host} port={self.db_port} "
            f"dbname={self.db_name} user={self.db_user} password={self.db_password}"
        )


config = ConfiguracionApp()
