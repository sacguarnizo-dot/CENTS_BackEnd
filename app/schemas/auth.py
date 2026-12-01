"""Schemas de autenticación: login, registro, recuperación y cambio de contraseña."""

from typing import Optional
from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    correo: str = Field(..., min_length=3, examples=["usuario@gmail.com"])
    contrasena: str = Field(..., min_length=1, examples=["Cents2026"])


class RegistroRequest(BaseModel):
    nombre_completo: str = Field(..., min_length=2, max_length=120, examples=["Steven Guarnizo"])
    correo: str = Field(..., min_length=3, examples=["nuevo@gmail.com"])
    contrasena: str = Field(..., min_length=8, examples=["MiClave2026"])
    confirmar_contrasena: str = Field(..., min_length=8, examples=["MiClave2026"])
    acepta_terminos: bool = Field(True)


class RecuperarContrasenaRequest(BaseModel):
    correo: str = Field(..., min_length=3, examples=["usuario@gmail.com"])


class CambiarContrasenaRequest(BaseModel):
    contrasena_actual: str = Field(..., min_length=1)
    nueva_contrasena: str = Field(..., min_length=8)
    confirmar_contrasena: str = Field(..., min_length=8)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    requiere_dos_pasos: bool = False
    usuario: dict


class MensajeResponse(BaseModel):
    mensaje: str
    detalle: Optional[str] = None
