"""Schemas del perfil de usuario."""

from typing import Optional
from pydantic import BaseModel, Field


class PerfilUsuarioOut(BaseModel):
    id: str
    nombre: str
    primer_nombre: str
    apellido: str
    correo: str
    telefono: str
    tipo_cuenta: str
    fecha_registro: str
    moneda: str
    idioma: str
    tema: str
    iniciales: str
    foto_nombre: Optional[str] = None
    ultima_actualizacion_clave: str = "hace 30 días"


class PerfilUsuarioUpdate(BaseModel):
    primer_nombre: Optional[str] = Field(None, min_length=1, max_length=60)
    apellido: Optional[str] = Field(None, max_length=60)
    nombre: Optional[str] = Field(None, min_length=1, max_length=120)
    correo: Optional[str] = Field(None, min_length=3, max_length=120)
    telefono: Optional[str] = Field(None, min_length=5, max_length=30)
