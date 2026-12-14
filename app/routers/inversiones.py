"""Blueprint de inversiones de renta fija y renta variable (`/api/inversiones`)."""

from flask import Blueprint, jsonify

from app.core.dependencias import obtener_usuario_actual_id
from app.core.errores import entero_valido, numero_valido, obtener_json_cuerpo, texto_requerido
from app.services import inversion_service

bp = Blueprint("inversiones", __name__, url_prefix="/inversiones")


@bp.get("/fija")
def listar_fijas():
    id_usuario = obtener_usuario_actual_id()
    return jsonify(inversion_service.listar_fijas(id_usuario)), 200


@bp.put("/fija/<int:id_inv>")
def editar_fija(id_inv: int):
    id_usuario = obtener_usuario_actual_id()
    datos = obtener_json_cuerpo()
    return jsonify(
        inversion_service.editar_fija(
            id_usuario,
            id_inv,
            descripcion=texto_requerido(datos, "descripcion", "descripción", 1, 150),
            entidad=texto_requerido(datos, "entidad", "entidad", 1, 120),
            tasa=str(datos.get("tasa", "0%")),
            dias=entero_valido(datos, "dias", "plazo en días", minimo=1),
            monto=numero_valido(datos, "monto", "monto", mayor_que=0.0),
            fecha=texto_requerido(datos, "fecha", "fecha", 4, 40),
        )
    ), 200


@bp.delete("/fija/<int:id_inv>")
def eliminar_fija(id_inv: int):
    id_usuario = obtener_usuario_actual_id()
    return jsonify(inversion_service.eliminar_fija(id_usuario, id_inv)), 200


@bp.get("/variable")
def listar_variables():
    id_usuario = obtener_usuario_actual_id()
    return jsonify(inversion_service.listar_variables(id_usuario)), 200


@bp.put("/variable/<int:id_inv>")
def editar_variable(id_inv: int):
    id_usuario = obtener_usuario_actual_id()
    datos = obtener_json_cuerpo()
    return jsonify(
        inversion_service.editar_variable(
            id_usuario,
            id_inv,
            accion=texto_requerido(datos, "accion", "acción", 1, 150),
            broker=texto_requerido(datos, "broker", "broker", 1, 120),
            costo=numero_valido(datos, "costo", "costo unitario", mayor_que=0.0, permitir_cero=True),
            cantidad=numero_valido(datos, "cantidad", "cantidad", mayor_que=0.0),
            comision=numero_valido(datos, "comision", "comisión", mayor_que=0.0, permitir_cero=True),
            costo_total=numero_valido(datos, "costo_total", "costo total", mayor_que=0.0, permitir_cero=True),
            fecha=texto_requerido(datos, "fecha", "fecha", 4, 40),
        )
    ), 200


@bp.delete("/variable/<int:id_inv>")
def eliminar_variable(id_inv: int):
    id_usuario = obtener_usuario_actual_id()
    return jsonify(inversion_service.eliminar_variable(id_usuario, id_inv)), 200
