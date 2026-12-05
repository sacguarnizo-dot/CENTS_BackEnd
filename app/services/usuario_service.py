"""Servicio de perfil de usuario."""

from dataclasses import asdict
from fastapi import HTTPException, status

from app.core.utilidades import calcular_iniciales
from app.models.entidades import DatosUsuario, EspacioFinanciero
from app.repositories.memoria import repositorio
from app.schemas.usuario import PerfilUsuarioUpdate


def serializar_usuario(usuario: DatosUsuario) -> dict:
    datos = asdict(usuario)
    datos.pop("contrasena_hash", None)
    return datos


def obtener_perfil(espacio: EspacioFinanciero) -> dict:
    return serializar_usuario(espacio.usuario)


def actualizar_perfil(espacio: EspacioFinanciero, datos: PerfilUsuarioUpdate) -> dict:
    usuario = espacio.usuario

    if datos.correo is not None:
        nuevo_correo = datos.correo.strip().lower()
        existente = repositorio.obtener_espacio_por_correo(nuevo_correo)
        if existente is not None and existente.usuario.id != usuario.id:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Ese correo electrónico ya pertenece a otra cuenta.",
            )
        repositorio.actualizar_correo_indice(usuario.correo, nuevo_correo, usuario.id)
        usuario.correo = nuevo_correo

    if datos.primer_nombre is not None:
        usuario.primer_nombre = datos.primer_nombre.strip()
    if datos.apellido is not None:
        usuario.apellido = datos.apellido.strip()

    if datos.nombre is not None:
        nombre_limpio = datos.nombre.strip()
        usuario.nombre = nombre_limpio
        if datos.primer_nombre is None and datos.apellido is None:
            partes = nombre_limpio.split(" ", 1)
            usuario.primer_nombre = partes[0]
            usuario.apellido = partes[1] if len(partes) > 1 else ""
    elif datos.primer_nombre is not None or datos.apellido is not None:
        usuario.nombre = f"{usuario.primer_nombre} {usuario.apellido}".strip()

    if datos.telefono is not None:
        usuario.telefono = datos.telefono.strip()

    usuario.iniciales = calcular_iniciales(usuario.primer_nombre, usuario.apellido)
    return serializar_usuario(usuario)


def registrar_foto_perfil(espacio: EspacioFinanciero, nombre_archivo: str, tamano_bytes: int) -> dict:
    extension = nombre_archivo.rsplit(".", 1)[-1].lower() if "." in nombre_archivo else ""
    if extension not in {"png", "jpg", "jpeg", "webp", "bmp"}:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Formato de imagen no válido. Usa PNG, JPG, WEBP o BMP.",
        )
    if tamano_bytes > 5 * 1024 * 1024:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="La fotografía supera el límite máximo de 5 MB.",
        )
    espacio.usuario.foto_nombre = nombre_archivo
    return serializar_usuario(espacio.usuario)
