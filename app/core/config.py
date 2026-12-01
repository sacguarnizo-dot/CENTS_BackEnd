"""
CENTS - Configuración general de la aplicación.

No incluye configuración ni credenciales de conexión a base de datos,
ni acoplamiento con el frontend.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class ConfiguracionApp:
    titulo: str = "CENTS API"
    descripcion: str = "API del sistema financiero personal CENTS"
    version: str = "1.0.0"
    prefijo_api: str = "/api"
    secreto_tokens: str = "cents-clave-local-desarrollo-cambiar-en-produccion"
    duracion_token_segundos: int = 60 * 60 * 24  # 24 horas
    permitir_modo_demo_sin_token: bool = True


config = ConfiguracionApp()
