"""Servicio de presupuestos y categorías (`presupuestos` + `categoria_gastos`)."""

from datetime import date
from typing import Dict, List, Optional

from app.core.errores import ErrorAPI
from app.core.utilidades import parsear_fecha
from app.models.entidades import presupuesto_a_frontend
from app import repositories


def _gastado_mes_por_categoria(id_usuario: int) -> Dict[int, float]:
    hoy = date.today()
    clave_actual = (hoy.year, hoy.month)
    totales: Dict[int, float] = {}
    for g in repositories.repo.listar_gastos(id_usuario):
        d = parsear_fecha(g.fecha)
        if d and (d.year, d.month) == clave_actual:
            totales[g.id_cat_gas] = totales.get(g.id_cat_gas, 0.0) + float(g.monto)
    return totales


def listar_presupuestos(id_usuario: int) -> List[Dict]:
    gastos_cat = _gastado_mes_por_categoria(id_usuario)
    resultado = []
    for p in repositories.repo.listar_presupuestos(id_usuario):
        nombre_cat = repositories.repo.nombre_categoria_gasto(p.id_cat_gas)
        resultado.append(presupuesto_a_frontend(p, nombre_cat, gastos_cat.get(p.id_cat_gas, 0.0)))
    return resultado


def crear_presupuesto(
    id_usuario: int,
    *,
    nombre: str,
    categoria: str,
    limite: float,
    periodo: str = "MENSUAL",
    mes_inicio: Optional[str] = None,
    descripcion: str = "",
) -> Dict:
    try:
        reg = repositories.repo.crear_presupuesto(
            id_usuario,
            nombre=nombre,
            categoria=categoria,
            monto_limite=limite,
            periodo=periodo,
            mes_inicio=mes_inicio,
            descripcion=descripcion,
        )
    except ValueError as exc:
        raise ErrorAPI(409, str(exc)) from exc
    gastos_cat = _gastado_mes_por_categoria(id_usuario)
    return presupuesto_a_frontend(
        reg,
        repositories.repo.nombre_categoria_gasto(reg.id_cat_gas),
        gastos_cat.get(reg.id_cat_gas, 0.0),
    )


def editar_limites(id_usuario: int, limites: Dict[str, float]) -> List[Dict]:
    repositories.repo.actualizar_limites_presupuesto(id_usuario, limites)
    return listar_presupuestos(id_usuario)


def eliminar_presupuesto(id_usuario: int, categoria: str) -> Dict:
    repositories.repo.eliminar_presupuesto_por_categoria(id_usuario, categoria)
    return {"ok": True}


def listar_categorias(id_usuario: int) -> List[str]:
    return [c.nombre for c in repositories.repo.listar_categorias_gasto(id_usuario)]


def crear_categoria(id_usuario: int, nombre: str) -> Dict:
    try:
        cat = repositories.repo.crear_categoria_gasto(id_usuario, nombre)
    except ValueError as exc:
        raise ErrorAPI(409, str(exc)) from exc
    return {"id": cat.id_cat_gas, "nombre": cat.nombre, "color": cat.color}


def eliminar_categoria(id_usuario: int, nombre: str) -> Dict:
    repositories.repo.eliminar_categoria_gasto(id_usuario, nombre)
    return {"ok": True}
