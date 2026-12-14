"""Blueprint de autenticación y gestión de sesión."""

from flask import Blueprint, jsonify

from app.core.dependencias import obtener_token_actual, obtener_usuario_actual_id
from app.core.errores import obtener_json_cuerpo, texto_requerido
from app.services import auth_service

bp = Blueprint("auth", __name__, url_prefix="/auth")


@bp.post("/login")
def login():
    datos = obtener_json_cuerpo()
    correo = texto_requerido(datos, "correo", "correo", min_len=3, max_len=120)
    campo_clave = "clave" if datos.get("clave") is not None else "contrasena"
    clave = texto_requerido(datos, campo_clave, "contraseña", min_len=1, max_len=200)
    return jsonify(auth_service.iniciar_sesion(correo, clave)), 200


@bp.post("/registro")
def registro():
    datos = obtener_json_cuerpo()
    campo_nom = "nombre" if datos.get("nombre") is not None else "nombre_completo"
    nombre = texto_requerido(datos, campo_nom, "nombre", min_len=2, max_len=120)
    correo = texto_requerido(datos, "correo", "correo", min_len=3, max_len=120)
    campo_clave = "clave" if datos.get("clave") is not None else "contrasena"
    clave = texto_requerido(datos, campo_clave, "contraseña", min_len=8, max_len=200)
    return jsonify(auth_service.registrar_usuario(nombre, correo, clave)), 201


@bp.post("/recuperar")
@bp.post("/recuperar-contrasena")
def recuperar():
    datos = obtener_json_cuerpo()
    correo = texto_requerido(datos, "correo", "correo", min_len=3, max_len=120)
    auth_service.solicitar_recuperacion(correo)
    return "", 204


@bp.get("/me")
def usuario_actual():
    id_usuario = obtener_usuario_actual_id()
    return jsonify(auth_service.obtener_usuario_actual(id_usuario)), 200


@bp.put("/clave")
@bp.post("/cambiar-contrasena")
def cambiar_clave():
    id_usuario = obtener_usuario_actual_id()
    datos = obtener_json_cuerpo()
    c_act = "actual" if datos.get("actual") is not None else "contrasena_actual"
    c_nva = "nueva" if datos.get("nueva") is not None else "nueva_contrasena"
    actual = texto_requerido(datos, c_act, "contraseña actual", min_len=1, max_len=200)
    nueva = texto_requerido(datos, c_nva, "nueva contraseña", min_len=8, max_len=200)
    return jsonify(auth_service.cambiar_contrasena(id_usuario, actual, nueva)), 200


@bp.post("/logout")
def logout():
    token = obtener_token_actual() or ""
    return jsonify(auth_service.cerrar_sesion(token)), 200
