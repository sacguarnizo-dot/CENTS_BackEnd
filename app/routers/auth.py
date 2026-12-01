"""Router de autenticación."""

from typing import Optional
from fastapi import APIRouter, Depends, status

from app.core.dependencias import obtener_espacio_actual, obtener_token_actual
from app.models.entidades import EspacioFinanciero
from app.schemas.auth import (
    CambiarContrasenaRequest,
    LoginRequest,
    MensajeResponse,
    RecuperarContrasenaRequest,
    RegistroRequest,
    TokenResponse,
)
from app.services import auth_service

router = APIRouter(prefix="/auth", tags=["Autenticación"])


@router.post("/login", response_model=TokenResponse, summary="Iniciar sesión")
def login(datos: LoginRequest):
    return auth_service.iniciar_sesion(datos)


@router.post("/registro", response_model=TokenResponse, status_code=status.HTTP_201_CREATED, summary="Crear cuenta")
def registro(datos: RegistroRequest):
    return auth_service.registrar_usuario(datos)


@router.post("/recuperar-contrasena", response_model=MensajeResponse, summary="Recuperar contraseña")
def recuperar_contrasena(datos: RecuperarContrasenaRequest):
    return auth_service.solicitar_recuperacion(datos)


@router.post("/cambiar-contrasena", response_model=MensajeResponse, summary="Cambiar contraseña")
def cambiar_contrasena(
    datos: CambiarContrasenaRequest,
    espacio: EspacioFinanciero = Depends(obtener_espacio_actual),
):
    return auth_service.cambiar_contrasena(espacio, datos)


@router.post("/logout", response_model=MensajeResponse, summary="Cerrar sesión")
def logout(token: Optional[str] = Depends(obtener_token_actual)):
    return auth_service.cerrar_sesion(token or "")
