"""Servicio de perfil y preferencias de usuario (`cuenta` + `perfil`)."""

import re
from typing import Dict, Optional

from app.core.errores import ErrorAPI
from app.models.entidades import (
    normalizar_idioma_sql,
    normalizar_moneda_sql,
    normalizar_tema_sql,
    usuario_a_frontend,
)
from app import repositories

_PATRON_CORREO = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def obtener_perfil(id_usuario: int) -> Dict:
    par = repositories.repo.obtener_cuenta_y_perfil(id_usuario)
    if par is None:
        raise ErrorAPI(404, "Usuario no encontrado.")
    return usuario_a_frontend(*par)


def actualizar_perfil(
    id_usuario: int,
    *,
    nombre: Optional[str] = None,
    primer_nombre: Optional[str] = None,
    apellido: Optional[str] = None,
    correo: Optional[str] = None,
    telefono: Optional[str] = None,
    foto: Optional[str] = None,
    moneda: Optional[str] = None,
    idioma: Optional[str] = None,
    tema: Optional[str] = None,
) -> Dict:
    nombre_completo: Optional[str] = None
    if primer_nombre is not None or apellido is not None:
        par_actual = repositories.repo.obtener_cuenta_y_perfil(id_usuario)
        if par_actual is None:
            raise ErrorAPI(404, "Usuario no encontrado.")
        u_actual = usuario_a_frontend(*par_actual)
        pn = (primer_nombre if primer_nombre is not None else u_actual["primer_nombre"]).strip()
        ap = (apellido if apellido is not None else u_actual["apellido"]).strip()
        nombre_completo = f"{pn} {ap}".strip()
    elif nombre is not None:
        nombre_completo = nombre.strip()

    if correo is not None and not _PATRON_CORREO.match(correo.strip()):
        raise ErrorAPI(422, "Ingresa un correo electrónico válido.")

    try:
        par = repositories.repo.actualizar_cuenta_y_perfil(
            id_usuario,
            nombre_completo=nombre_completo,
            correo_electronico=correo,
            telefono=telefono,
            foto=foto,
            moneda_principal=normalizar_moneda_sql(moneda) if moneda is not None else None,
            idioma=normalizar_idioma_sql(idioma) if idioma is not None else None,
            tema_apariencia=normalizar_tema_sql(tema) if tema is not None else None,
        )
    except ValueError as exc:
        raise ErrorAPI(409, str(exc)) from exc

    if par is None:
        raise ErrorAPI(404, "Usuario no encontrado.")
    return {"usuario": usuario_a_frontend(*par)}
