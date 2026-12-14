"""Blueprint de categorías de gastos (`/api/categorias`)."""

from flask import Blueprint, jsonify

from app.core.dependencias import obtener_usuario_actual_id
from app.core.errores import obtener_json_cuerpo, texto_requerido
from app.services import presupuesto_service

bp = Blueprint("categorias", __name__, url_prefix="/categorias")


@bp.get("")
def listar():
    id_usuario = obtener_usuario_actual_id()
    return jsonify(presupuesto_service.listar_categorias(id_usuario)), 200


@bp.post("")
def crear():
    id_usuario = obtener_usuario_actual_id()
    datos = obtener_json_cuerpo()
    nombre = texto_requerido(datos, "nombre", "nombre", min_len=1, max_len=80)
    return jsonify(presupuesto_service.crear_categoria(id_usuario, nombre)), 201


@bp.delete("/<path:nombre>")
def eliminar(nombre: str):
    id_usuario = obtener_usuario_actual_id()
    return jsonify(presupuesto_service.eliminar_categoria(id_usuario, nombre)), 200
