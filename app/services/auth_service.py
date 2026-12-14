"""Servicio de autenticación (login, registro, recuperación, sesión y cambio de contraseña)."""

import re
from typing import Dict

from app.core.errores import ErrorAPI
from app.core.seguridad import (
    crear_token_acceso,
    hashear_contrasena,
    validar_fortaleza_contrasena,
    verificar_contrasena,
)
from app.models.entidades import usuario_a_frontend
from app import repositories

_PATRON_CORREO = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _validar_correo(correo: str) -> str:
    limpio = correo.strip().lower()
    if not _PATRON_CORREO.match(limpio):
        raise ErrorAPI(422, "Ingresa un correo electrónico válido.")
    return limpio


def iniciar_sesion(correo: str, clave: str) -> Dict:
    correo_norm = _validar_correo(correo)
    cuenta = repositories.repo.obtener_cuenta_por_correo(correo_norm)
    if cuenta is None or not verificar_contrasena(clave, cuenta.contrasena):
        raise ErrorAPI(401, "Correo o contraseña incorrectos.")

    par = repositories.repo.obtener_cuenta_y_perfil(cuenta.id_usuario)
    if par is None:
        raise ErrorAPI(500, "Perfil de usuario inconsistente.")
    cuenta, perfil = par
    token = crear_token_acceso(str(cuenta.id_usuario), cuenta.correo_electronico)
    return {
        "token": token,
        "access_token": token,
        "usuario": usuario_a_frontend(cuenta, perfil),
    }


def registrar_usuario(nombre: str, correo: str, clave: str) -> Dict:
    correo_norm = _validar_correo(correo)
    err = validar_fortaleza_contrasena(clave)
    if err:
        raise ErrorAPI(422, err)

    try:
        cuenta, perfil = repositories.repo.crear_cuenta_y_perfil(
            nombre_completo=nombre,
            correo_electronico=correo_norm,
            contrasena_hash=hashear_contrasena(clave),
        )
    except ValueError as exc:
        raise ErrorAPI(409, str(exc)) from exc

    token = crear_token_acceso(str(cuenta.id_usuario), cuenta.correo_electronico)
    return {
        "token": token,
        "access_token": token,
        "usuario": usuario_a_frontend(cuenta, perfil),
    }


def obtener_usuario_actual(id_usuario: int) -> Dict:
    par = repositories.repo.obtener_cuenta_y_perfil(id_usuario)
    if par is None:
        raise ErrorAPI(404, "Usuario no encontrado.")
    return {"usuario": usuario_a_frontend(*par)}


def cambiar_contrasena(id_usuario: int, actual: str, nueva: str) -> Dict:
    par = repositories.repo.obtener_cuenta_y_perfil(id_usuario)
    if par is None:
        raise ErrorAPI(404, "Usuario no encontrado.")
    cuenta, _ = par

    if not verificar_contrasena(actual, cuenta.contrasena):
        raise ErrorAPI(400, "La contraseña actual no es correcta.")

    err = validar_fortaleza_contrasena(nueva)
    if err:
        raise ErrorAPI(422, err)

    if actual == nueva:
        raise ErrorAPI(400, "La nueva contraseña debe ser distinta de la actual.")

    repositories.repo.actualizar_contrasena(id_usuario, hashear_contrasena(nueva))
    return {"ok": True, "mensaje": "Contraseña actualizada correctamente."}


def solicitar_recuperacion(correo: str) -> None:
    _validar_correo(correo)


def cerrar_sesion(token: str) -> Dict:
    if token:
        repositories.repo.revocar_token(token)
    return {"ok": True, "mensaje": "Sesión cerrada"}
