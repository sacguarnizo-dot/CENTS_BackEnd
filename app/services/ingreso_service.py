"""Servicio de ingresos (`transacciones_ingresos` + `categoria_ingresos`)."""

from typing import Dict, List

from app.core.errores import ErrorAPI
from app.models.entidades import ingreso_a_frontend
from app import repositories


def listar_ingresos(id_usuario: int) -> List[Dict]:
    regs = repositories.repo.listar_ingresos(id_usuario)
    return [ingreso_a_frontend(i, repositories.repo.nombre_categoria_ingreso(i.id_cat_ing)) for i in regs]


def crear_ingreso(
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
        reg = repositories.repo.crear_ingreso(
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
    return ingreso_a_frontend(reg, repositories.repo.nombre_categoria_ingreso(reg.id_cat_ing))


def editar_ingreso(
    id_usuario: int,
    id_ingreso: int,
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
        reg = repositories.repo.actualizar_ingreso(
            id_usuario,
            id_ingreso,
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
        raise ErrorAPI(404, "Ingreso no encontrado.")
    return ingreso_a_frontend(reg, repositories.repo.nombre_categoria_ingreso(reg.id_cat_ing))


def eliminar_ingreso(id_usuario: int, id_ingreso: int) -> Dict:
    if not repositories.repo.eliminar_ingreso(id_usuario, id_ingreso):
        raise ErrorAPI(404, "Ingreso no encontrado.")
    return {"ok": True}
