"""Dependencias de autenticación Bearer para rutas Flask."""

from typing import Optional
from flask import request

from app.core.errores import ErrorAPI
from app.core.seguridad import decodificar_token_acceso
from app.repositories import repo as _repo


def obtener_token_actual() -> Optional[str]:
    cabecera = request.headers.get("Authorization", "")
    if cabecera.lower().startswith("bearer "):
        token = cabecera[7:].strip()
        return token or None
    return None


def obtener_usuario_actual_id() -> int:
    """Resuelve el `id_usuario` autenticado a partir del token Bearer."""
    from app.repositories import repo  # consulta el repositorio activo en caliente

    token = obtener_token_actual()
    if not token:
        raise ErrorAPI(401, "Autenticación requerida.")

    if repo.token_esta_revocado(token):
        raise ErrorAPI(401, "La sesión ha sido cerrada. Inicia sesión nuevamente.")

    payload = decodificar_token_acceso(token)
    if payload is None:
        raise ErrorAPI(401, "Token inválido o expirado.")

    try:
        id_usuario = int(payload.get("sub", ""))
    except (TypeError, ValueError) as exc:
        raise ErrorAPI(401, "Token inválido.") from exc

    if repo.obtener_cuenta_y_perfil(id_usuario) is None:
        raise ErrorAPI(401, "Usuario asociado al token no encontrado.")
    return id_usuario
