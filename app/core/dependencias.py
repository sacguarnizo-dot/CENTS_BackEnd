"""Dependencias compartidas para la resolución del usuario autenticado."""

from typing import Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.config import config
from app.core.seguridad import decodificar_token_acceso
from app.models.entidades import EspacioFinanciero
from app.repositories.memoria import repositorio

esquema_bearer = HTTPBearer(auto_error=False)


def obtener_token_actual(
    credenciales: Optional[HTTPAuthorizationCredentials] = Depends(esquema_bearer),
) -> Optional[str]:
    return credenciales.credentials if credenciales else None


def obtener_espacio_actual(
    token: Optional[str] = Depends(obtener_token_actual),
) -> EspacioFinanciero:
    """
    Resuelve el espacio financiero del usuario según el token Bearer.
    Si no se envía token y el modo demo sin token está activo, utiliza la cuenta demo.
    """
    if not token:
        if config.permitir_modo_demo_sin_token:
            return repositorio.obtener_espacio_demo()
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Autenticación requerida.",
        )

    if token in repositorio.tokens_revocados:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="La sesión ha sido cerrada. Inicia sesión nuevamente.",
        )

    payload = decodificar_token_acceso(token)
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido o expirado.",
        )

    espacio = repositorio.obtener_espacio_por_id(payload.get("sub", ""))
    if espacio is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario asociado al token no encontrado.",
        )
    return espacio
