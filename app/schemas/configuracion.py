"""Schemas de configuración, preferencias, notificaciones, seguridad y privacidad."""

from typing import Dict, List, Literal, Optional
from pydantic import BaseModel


class PreferenciasUpdate(BaseModel):
    moneda: Optional[Literal["USD ($)", "EUR (€)", "MXN (Peso)"]] = None
    idioma: Optional[Literal["Español (ES)", "English (EN)", "Português (PT)"]] = None
    tema: Optional[Literal["claro", "oscuro", "sistema"]] = None


class NotificacionesConfig(BaseModel):
    general: bool = True
    presupuesto: bool = True
    pagos: bool = True
    resumen: bool = False
    consejos: bool = True
    novedades: bool = False


class NotificacionesUpdate(BaseModel):
    general: Optional[bool] = None
    presupuesto: Optional[bool] = None
    pagos: Optional[bool] = None
    resumen: Optional[bool] = None
    consejos: Optional[bool] = None
    novedades: Optional[bool] = None


class SeguridadConfig(BaseModel):
    dos_pasos: bool = False
    alertas_acceso: bool = True


class SeguridadUpdate(BaseModel):
    dos_pasos: Optional[bool] = None
    alertas_acceso: Optional[bool] = None


class ConfiguracionCompletaOut(BaseModel):
    moneda: str
    idioma: str
    tema: str
    notificaciones: NotificacionesConfig
    seguridad: SeguridadConfig


class SeccionLegal(BaseModel):
    titulo: str
    contenido: str


class PrivacidadOut(BaseModel):
    ultima_actualizacion_terminos: str
    terminos: List[SeccionLegal]
    politica_privacidad: List[SeccionLegal]
