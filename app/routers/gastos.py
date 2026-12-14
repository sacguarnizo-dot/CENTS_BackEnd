"""Blueprint de gastos (`/api/gastos`)."""

from datetime import date
from flask import Blueprint, jsonify

from app.core.dependencias import obtener_usuario_actual_id
from app.core.errores import numero_valido, obtener_json_cuerpo, texto_opcional, texto_requerido
from app.services import gasto_service

bp = Blueprint("gastos", __name__, url_prefix="/gastos")


def _leer_payload_gasto(datos: dict) -> dict:
    return {
        "fecha": texto_opcional(datos, "fecha", defecto=date.today().isoformat(), max_len=40),
        "descripcion": texto_requerido(datos, "descripcion", "descripción", min_len=1, max_len=200),
        "categoria": texto_opcional(datos, "categoria", defecto="Alimentación", max_len=80),
        "metodo": texto_opcional(datos, "metodo", defecto="Tarjeta", max_len=60),
        "monto": numero_valido(datos, "monto", "monto", mayor_que=0.0),
        "notas": texto_opcional(datos, "notas", defecto="", max_len=500),
        "comprobante": texto_opcional(datos, "comprobante", defecto="", max_len=500),
    }


@bp.get("")
def listar():
    id_usuario = obtener_usuario_actual_id()
    return jsonify(gasto_service.listar_gastos(id_usuario)), 200


@bp.post("")
def crear():
    id_usuario = obtener_usuario_actual_id()
    datos = obtener_json_cuerpo()
    return jsonify(gasto_service.crear_gasto(id_usuario, **_leer_payload_gasto(datos))), 201


@bp.put("/<int:id_gasto>")
def editar(id_gasto: int):
    id_usuario = obtener_usuario_actual_id()
    datos = obtener_json_cuerpo()
    return jsonify(gasto_service.editar_gasto(id_usuario, id_gasto, **_leer_payload_gasto(datos))), 200


@bp.delete("/<int:id_gasto>")
def eliminar(id_gasto: int):
    id_usuario = obtener_usuario_actual_id()
    return jsonify(gasto_service.eliminar_gasto(id_usuario, id_gasto)), 200
