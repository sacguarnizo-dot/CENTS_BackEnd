"""Blueprint de ingresos (`/api/ingresos`)."""

from datetime import date
from flask import Blueprint, jsonify

from app.core.dependencias import obtener_usuario_actual_id
from app.core.errores import numero_valido, obtener_json_cuerpo, texto_opcional, texto_requerido
from app.services import ingreso_service

bp = Blueprint("ingresos", __name__, url_prefix="/ingresos")


def _leer_payload_ingreso(datos: dict) -> dict:
    return {
        "fecha": texto_opcional(datos, "fecha", defecto=date.today().isoformat(), max_len=40),
        "descripcion": texto_requerido(datos, "descripcion", "descripción", min_len=1, max_len=200),
        "categoria": texto_opcional(datos, "categoria", defecto="Salario", max_len=80),
        "metodo": texto_opcional(datos, "metodo", defecto="Transferencia", max_len=60),
        "monto": numero_valido(datos, "monto", "monto", mayor_que=0.0),
        "notas": texto_opcional(datos, "notas", defecto="", max_len=500),
        "comprobante": texto_opcional(datos, "comprobante", defecto="", max_len=500),
    }


@bp.get("")
def listar():
    id_usuario = obtener_usuario_actual_id()
    return jsonify(ingreso_service.listar_ingresos(id_usuario)), 200


@bp.post("")
def crear():
    id_usuario = obtener_usuario_actual_id()
    datos = obtener_json_cuerpo()
    return jsonify(ingreso_service.crear_ingreso(id_usuario, **_leer_payload_ingreso(datos))), 201


@bp.put("/<int:id_ingreso>")
def editar(id_ingreso: int):
    id_usuario = obtener_usuario_actual_id()
    datos = obtener_json_cuerpo()
    return jsonify(ingreso_service.editar_ingreso(id_usuario, id_ingreso, **_leer_payload_ingreso(datos))), 200


@bp.delete("/<int:id_ingreso>")
def eliminar(id_ingreso: int):
    id_usuario = obtener_usuario_actual_id()
    return jsonify(ingreso_service.eliminar_ingreso(id_usuario, id_ingreso)), 200
