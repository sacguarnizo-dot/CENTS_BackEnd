"""Servicio de gastos (`transacciones_gastos` + `categoria_gastos`)."""

from typing import Dict, List

from app.core.errores import ErrorAPI
from app.models.entidades import gasto_a_frontend
from app import repositories


def listar_gastos(id_usuario: int) -> List[Dict]:
    regs = repositories.repo.listar_gastos(id_usuario)
    return [gasto_a_frontend(g, repositories.repo.nombre_categoria_gasto(g.id_cat_gas)) for g in regs]


def crear_gasto(
    id_usuario: int,
    *,
    fecha: str,
    descripcion: str,
    categoria: str,
    metodo: str,
    monto: float,
    notas: str = "",
    comprobante: str = "",
) -> Dict:
    try:
        reg = repositories.repo.crear_gasto(
            id_usuario,
            fecha=fecha,
            descripcion=descripcion,
            categoria=categoria,
            metodo_pago=metodo,
            monto=monto,
            nota=notas,
            comprobante=comprobante,
        )
    except ValueError as exc:
        raise ErrorAPI(422, str(exc)) from exc
    return gasto_a_frontend(reg, repositories.repo.nombre_categoria_gasto(reg.id_cat_gas))


def editar_gasto(
    id_usuario: int,
    id_gasto: int,
    *,
    fecha: str,
    descripcion: str,
    categoria: str,
    metodo: str,
    monto: float,
    notas: str = "",
    comprobante: str = "",
) -> Dict:
    try:
        reg = repositories.repo.actualizar_gasto(
            id_usuario,
            id_gasto,
            fecha=fecha,
            descripcion=descripcion,
            categoria=categoria,
            metodo_pago=metodo,
            monto=monto,
            nota=notas,
            comprobante=comprobante,
        )
    except ValueError as exc:
        raise ErrorAPI(422, str(exc)) from exc
    if reg is None:
        raise ErrorAPI(404, "Gasto no encontrado.")
    return gasto_a_frontend(reg, repositories.repo.nombre_categoria_gasto(reg.id_cat_gas))


def eliminar_gasto(id_usuario: int, id_gasto: int) -> Dict:
    if not repositories.repo.eliminar_gasto(id_usuario, id_gasto):
        raise ErrorAPI(404, "Gasto no encontrado.")
    return {"ok": True}
