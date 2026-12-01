"""Servicio de autenticación: login, registro, recuperación y cambio de contraseña."""

from fastapi import HTTPException, status

from app.core.seguridad import (
    crear_token_acceso,
    hashear_contrasena,
    validar_fortaleza_contrasena,
    verificar_contrasena,
)
from app.repositories.memoria import repositorio
from app.schemas.auth import (
    CambiarContrasenaRequest,
    LoginRequest,
    RecuperarContrasenaRequest,
    RegistroRequest,
)
from app.services.usuario_service import serializar_usuario


def iniciar_sesion(datos: LoginRequest) -> dict:
    espacio = repositorio.obtener_espacio_por_correo(datos.correo)
    if espacio is None or not verificar_contrasena(datos.contrasena, espacio.usuario.contrasena_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Correo electrónico o contraseña incorrectos.",
        )
    token = crear_token_acceso(espacio.usuario.id, espacio.usuario.correo)
    return {
        "access_token": token,
        "token_type": "bearer",
        "requiere_dos_pasos": espacio.seguridad.get("dos_pasos", False),
        "usuario": serializar_usuario(espacio.usuario),
    }


def registrar_usuario(datos: RegistroRequest) -> dict:
    if not datos.acepta_terminos:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Debes aceptar los términos y condiciones para crear una cuenta.",
        )
    if datos.contrasena != datos.confirmar_contrasena:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Las contraseñas no coinciden.",
        )
    error_clave = validar_fortaleza_contrasena(datos.contrasena)
    if error_clave:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=error_clave)

    if repositorio.obtener_espacio_por_correo(datos.correo) is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ya existe una cuenta registrada con ese correo electrónico.",
        )

    espacio = repositorio.crear_usuario(
        nombre_completo=datos.nombre_completo,
        correo=datos.correo,
        contrasena=datos.contrasena,
    )
    token = crear_token_acceso(espacio.usuario.id, espacio.usuario.correo)
    return {
        "access_token": token,
        "token_type": "bearer",
        "requiere_dos_pasos": False,
        "usuario": serializar_usuario(espacio.usuario),
    }


def solicitar_recuperacion(datos: RecuperarContrasenaRequest) -> dict:
    # Respuesta uniforme por seguridad (sin filtrar existencia del correo)
    return {
        "mensaje": "Si el correo está registrado, recibirás un enlace para restablecer tu contraseña.",
        "detalle": f"Revisa también tu carpeta de correo no deseado ({datos.correo.strip()}).",
    }


def cambiar_contrasena(espacio, datos: CambiarContrasenaRequest) -> dict:
    if not verificar_contrasena(datos.contrasena_actual, espacio.usuario.contrasena_hash):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="La contraseña actual no es correcta.",
        )
    if datos.nueva_contrasena != datos.confirmar_contrasena:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="La nueva contraseña y su confirmación no coinciden.",
        )
    error_clave = validar_fortaleza_contrasena(datos.nueva_contrasena)
    if error_clave:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=error_clave)

    espacio.usuario.contrasena_hash = hashear_contrasena(datos.nueva_contrasena)
    espacio.usuario.ultima_actualizacion_clave = "hoy"
    return {"mensaje": "Contraseña actualizada correctamente."}


def cerrar_sesion(token: str) -> dict:
    if token:
        repositorio.tokens_revocados.add(token)
    return {"mensaje": "Sesión cerrada correctamente."}
