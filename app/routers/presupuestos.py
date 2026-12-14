"""Blueprint de presupuestos (`/api/presupuestos`)."""

from flask import Blueprint, jsonify

from app.core.dependencias import obtener_usuario_actual_id
from app.core.errores import ErrorAPI, numero_valido, obtener_json_cuerpo, texto_opcional, texto_requerido
from app.services import presupuesto_service

bp = Blueprint("presupuestos", __name__, url_prefix="/presupuestos")


@bp.get("")
def listar():
    id_usuario = obtener_usuario_actual_id()
    return jsonify(presupuesto_service.listar_presupuestos(id_usuario)), 200


@bp.post("")
def crear():
    id_usuario = obtener_usuario_actual_id()
    datos = obtener_json_cuerpo()
    categoria = texto_requerido(datos, "categoria", "categoría", min_len=1, max_len=80)
    nombre = texto_opcional(datos, "nombre", defecto=categoria, max_len=120)
    limite = numero_valido(datos, "limite", "monto límite", mayor_que=0.0)
    periodo = texto_opcional(datos, "periodo", defecto="MENSUAL", max_len=20).upper()
    mes_inicio = texto_opcional(datos, "mes_inicio", defecto="", max_len=30) or None
    descripcion = texto_opcional(datos, "descripcion", defecto="", max_len=300)
    return jsonify(
        presupuesto_service.crear_presupuesto(
            id_usuario,
            nombre=nombre,
            categoria=categoria,
            limite=limite,
            periodo=periodo,
            mes_inicio=mes_inicio,
            descripcion=descripcion,
        )
    ), 201


@bp.put("/limites")
def actualizar_limites():
    id_usuario = obtener_usuario_actual_id()
    datos = obtener_json_cuerpo()
    limites = datos.get("limites")
    if not isinstance(limites, dict):
        raise ErrorAPI(422, "El campo 'limites' debe ser un diccionario {categoria: monto}.")
    return jsonify(presupuesto_service.editar_limites(id_usuario, limites)), 200


@bp.delete("/<path:categoria>")
def eliminar(categoria: str):
    id_usuario = obtener_usuario_actual_id()
    return jsonify(presupuesto_service.eliminar_presupuesto(id_usuario, categoria)), 200
