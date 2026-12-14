"""Servicio de inversiones (`inversion_renta_fija` e `inversion_renta_variable`)."""

from typing import Dict, List

from app.core.errores import ErrorAPI
from app.models.entidades import (
    inversion_fija_a_frontend,
    inversion_variable_a_frontend,
    parsear_tasa,
)
from app import repositories


def listar_fijas(id_usuario: int) -> List[Dict]:
    return [inversion_fija_a_frontend(r) for r in repositories.repo.listar_inversiones_fijas(id_usuario)]


def editar_fija(
    id_usuario: int,
    id_inv: int,
    *,
    descripcion: str,
    entidad: str,
    tasa: str,
    dias: int,
    monto: float,
    fecha: str,
) -> Dict:
    try:
        reg = repositories.repo.actualizar_inversion_fija(
            id_usuario,
            id_inv,
            instrumento=descripcion,
            entidad=entidad,
            tasa_interes=parsear_tasa(tasa),
            plazo_dias=int(dias),
            capital_invertido=float(monto),
            fecha_inicio=fecha,
        )
    except ValueError as exc:
        raise ErrorAPI(422, str(exc)) from exc
    if reg is None:
        raise ErrorAPI(404, "Inversión de renta fija no encontrada.")
    return inversion_fija_a_frontend(reg)


def eliminar_fija(id_usuario: int, id_inv: int) -> Dict:
    if not repositories.repo.eliminar_inversion_fija(id_usuario, id_inv):
        raise ErrorAPI(404, "Inversión de renta fija no encontrada.")
    return {"ok": True}


def listar_variables(id_usuario: int) -> List[Dict]:
    return [inversion_variable_a_frontend(r) for r in repositories.repo.listar_inversiones_variables(id_usuario)]


def editar_variable(
    id_usuario: int,
    id_inv: int,
    *,
    accion: str,
    broker: str,
    costo: float,
    cantidad: float,
    comision: float,
    costo_total: float,
    fecha: str,
) -> Dict:
    try:
        reg = repositories.repo.actualizar_inversion_variable(
            id_usuario,
            id_inv,
            accion=accion,
            broker_entidad=broker,
            precio_unitario=float(costo),
            cantidad=float(cantidad),
            comision=float(comision),
            costo_total=float(costo_total),
            fecha_operacion=fecha,
        )
    except ValueError as exc:
        raise ErrorAPI(422, str(exc)) from exc
    if reg is None:
        raise ErrorAPI(404, "Inversión de renta variable no encontrada.")
    return inversion_variable_a_frontend(reg)


def eliminar_variable(id_usuario: int, id_inv: int) -> Dict:
    if not repositories.repo.eliminar_inversion_variable(id_usuario, id_inv):
        raise ErrorAPI(404, "Inversión de renta variable no encontrada.")
    return {"ok": True}
