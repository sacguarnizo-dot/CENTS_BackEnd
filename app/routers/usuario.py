"""Blueprint del perfil y preferencias del usuario (`cuenta` + `perfil`)."""

from flask import Blueprint, jsonify

from app.core.dependencias import obtener_usuario_actual_id
from app.core.errores import obtener_json_cuerpo, texto_opcional, texto_requerido
from app.services import usuario_service

bp = Blueprint("perfil", __name__, url_prefix="/perfil")


@bp.get("")
def obtener_perfil():
    id_usuario = obtener_usuario_actual_id()
    return jsonify(usuario_service.obtener_perfil(id_usuario)), 200


@bp.put("")
def actualizar_perfil():
    id_usuario = obtener_usuario_actual_id()
    datos = obtener_json_cuerpo()
    return jsonify(
        usuario_service.actualizar_perfil(
            id_usuario,
            nombre=texto_requerido(datos, "nombre", "nombre", 1, 120) if datos.get("nombre") is not None else None,
            primer_nombre=(
                texto_requerido(datos, "primer_nombre", "primer_nombre", 1, 60)
                if datos.get("primer_nombre") is not None else None
            ),
            apellido=texto_opcional(datos, "apellido", max_len=60) if "apellido" in datos else None,
            correo=texto_requerido(datos, "correo", "correo", 3, 120) if datos.get("correo") is not None else None,
            telefono=texto_opcional(datos, "telefono", max_len=30) if "telefono" in datos else None,
            foto=texto_opcional(datos, "foto", max_len=500) if "foto" in datos else None,
            moneda=texto_opcional(datos, "moneda", max_len=30) if "moneda" in datos else None,
            idioma=texto_opcional(datos, "idioma", max_len=30) if "idioma" in datos else None,
            tema=texto_opcional(datos, "tema", max_len=30) if "tema" in datos else None,
        )
    ), 200
