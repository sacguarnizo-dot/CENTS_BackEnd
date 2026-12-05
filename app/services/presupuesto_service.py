"""Servicio de presupuestos y categorías."""

from typing import Optional
from fastapi import HTTPException, status

from app.models.entidades import (
    CATEGORIAS_INGRESO_DEFECTO,
    METODOS_GASTO_DEFECTO,
    METODOS_INGRESO_DEFECTO,
    EspacioFinanciero,
)
from app.repositories.memoria import repositorio
from app.schemas.presupuesto import CategoriaCreate, PresupuestoCreate, PresupuestoUpdate


def _estado_y_color(porcentaje: int):
    if porcentaje > 100:
        return "¡Presupuesto excedido!", [0.937, 0.267, 0.267, 1]
    if porcentaje >= 85:
        return "Cerca del límite", [0.96, 0.62, 0.04, 1]
    return "Dentro del presupuesto", [0.086, 0.686, 0.38, 1]


def recalcular_presupuesto_categoria(espacio: EspacioFinanciero, categoria: str, delta_monto: float) -> None:
    """Ajusta el monto gastado, porcentaje, estado y color de los presupuestos asociados."""
    for p in espacio.presupuestos:
        if p["categoria"].lower() == categoria.strip().lower():
            p["gastado"] = round(max(0.0, p["gastado"] + delta_monto), 2)
            pct = int((p["gastado"] / p["limite"]) * 100) if p["limite"] > 0 else 0
            p["porcentaje"] = pct
            p["estado"], p["color"] = _estado_y_color(pct)


def evaluar_alerta_presupuesto(espacio: EspacioFinanciero, categoria: str) -> Optional[dict]:
    """Devuelve alerta y consejo cuando la categoría alcanza >=85% o supera el 100%."""
    if not (espacio.notificaciones.get("general", True) and espacio.notificaciones.get("presupuesto", True)):
        return None
    p = next((item for item in espacio.presupuestos if item["categoria"].lower() == categoria.strip().lower()), None)
    if p is None or p["porcentaje"] < 85:
        return None
    pct = p["porcentaje"]
    gastado = p["gastado"]
    limite = p["limite"]
    if pct > 100:
        excedente = round(gastado - limite, 2)
        return {
            "nivel": "peligro",
            "categoria": p["categoria"],
            "gastado": gastado,
            "limite": limite,
            "porcentaje": pct,
            "excedente": excedente,
            "restante": 0.0,
            "titulo": f"¡Presupuesto excedido en {p['categoria']}!",
            "mensaje": f"Llevas ${gastado:,.2f} de ${limite:,.2f} ({pct}%), superando tu límite por ${excedente:,.2f}.",
            "consejo": f"Consejo: Pausa gastos no esenciales en «{p['categoria']}» el resto del mes o ajusta tu límite desde Presupuestos.",
        }
    restante = round(max(0.0, limite - gastado), 2)
    return {
        "nivel": "advertencia",
        "categoria": p["categoria"],
        "gastado": gastado,
        "limite": limite,
        "porcentaje": pct,
        "excedente": 0.0,
        "restante": restante,
        "titulo": f"Cerca del límite en {p['categoria']}",
        "mensaje": f"Ya utilizaste el {pct}% de tu presupuesto (${gastado:,.2f} de ${limite:,.2f}). Te quedan ${restante:,.2f}.",
        "consejo": f"Consejo: Prioriza solo consumos necesarios en «{p['categoria']}» para cerrar el mes sin exceder tu meta.",
    }


def obtener_alertas_presupuesto(espacio: EspacioFinanciero) -> list:
    alertas = []
    for p in espacio.presupuestos:
        if p["porcentaje"] >= 85:
            alerta = evaluar_alerta_presupuesto(espacio, p["categoria"])
            if alerta:
                alertas.append(alerta)
    return alertas


def recalcular_total_presupuestos(espacio: EspacioFinanciero) -> None:
    suma_limites = round(sum(p["limite"] for p in espacio.presupuestos), 2)
    if suma_limites > 0:
        espacio.presupuesto_total = max(espacio.presupuesto_total, suma_limites)


def obtener_resumen_presupuestos(espacio: EspacioFinanciero, categoria: Optional[str] = None) -> dict:
    if categoria:
        lista = [p for p in espacio.presupuestos if p["categoria"].lower() == categoria.strip().lower()]
    else:
        lista = list(espacio.presupuestos)

    total = round(espacio.presupuesto_total, 2)
    gastado = round(espacio.total_gastado, 2)
    disponible = round(total - gastado, 2)
    pct = int((gastado / total) * 100) if total > 0 else 0
    return {
        "presupuesto_total": total,
        "total_gastado": gastado,
        "disponible": disponible,
        "porcentaje_utilizado": pct,
        "presupuestos": lista,
        "categorias": list(espacio.categorias),
    }


def crear_presupuesto(espacio: EspacioFinanciero, datos: PresupuestoCreate) -> dict:
    categoria = datos.categoria.strip() or datos.nombre.strip()
    if not any(c.lower() == categoria.lower() for c in espacio.categorias):
        espacio.categorias.append(categoria)

    nuevo = {
        "id": repositorio.siguiente_id(espacio, "presupuesto"),
        "categoria": categoria,
        "nombre": datos.nombre.strip(),
        "periodo": datos.periodo.strip(),
        "mes_inicio": datos.mes_inicio.strip(),
        "descripcion": (datos.descripcion or "").strip(),
        "gastado": 0.0,
        "limite": round(float(datos.limite), 2),
        "porcentaje": 0,
        "estado": "Dentro del presupuesto",
        "color": [0.086, 0.686, 0.38, 1],
    }
    espacio.presupuestos.append(nuevo)
    espacio.presupuesto_total = round(espacio.presupuesto_total + nuevo["limite"], 2)
    return nuevo


def actualizar_presupuesto(espacio: EspacioFinanciero, presupuesto_id: int, datos: PresupuestoUpdate) -> dict:
    presupuesto = next((p for p in espacio.presupuestos if p["id"] == presupuesto_id), None)
    if presupuesto is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Presupuesto no encontrado.")

    cambios = datos.model_dump(exclude_none=True)
    if "limite" in cambios:
        limite_anterior = presupuesto["limite"]
        nuevo_limite = round(float(cambios["limite"]), 2)
        presupuesto["limite"] = nuevo_limite
        espacio.presupuesto_total = round(max(0.0, espacio.presupuesto_total - limite_anterior + nuevo_limite), 2)
        pct = int((presupuesto["gastado"] / nuevo_limite) * 100) if nuevo_limite > 0 else 0
        presupuesto["porcentaje"] = pct
        presupuesto["estado"], presupuesto["color"] = _estado_y_color(pct)

    for campo in ("nombre", "categoria", "periodo", "mes_inicio", "descripcion"):
        if campo in cambios:
            presupuesto[campo] = cambios[campo].strip()

    respuesta = dict(presupuesto)
    respuesta["alerta_presupuesto"] = evaluar_alerta_presupuesto(espacio, presupuesto["categoria"])
    return respuesta


def eliminar_presupuesto(espacio: EspacioFinanciero, presupuesto_id: int) -> None:
    presupuesto = next((p for p in espacio.presupuestos if p["id"] == presupuesto_id), None)
    if presupuesto is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Presupuesto no encontrado.")
    espacio.presupuestos = [p for p in espacio.presupuestos if p["id"] != presupuesto_id]
    espacio.presupuesto_total = round(max(0.0, espacio.presupuesto_total - presupuesto["limite"]), 2)


def listar_categorias(espacio: EspacioFinanciero) -> dict:
    return {
        "categorias_gasto": list(espacio.categorias),
        "categorias_ingreso": list(CATEGORIAS_INGRESO_DEFECTO),
        "metodos_gasto": list(METODOS_GASTO_DEFECTO),
        "metodos_ingreso": list(METODOS_INGRESO_DEFECTO),
    }


def crear_categoria(espacio: EspacioFinanciero, datos: CategoriaCreate) -> dict:
    nombre = datos.nombre.strip()
    if any(c.lower() == nombre.lower() for c in espacio.categorias):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ya existe una categoría con ese nombre.",
        )
    espacio.categorias.append(nombre)
    presupuesto_creado = None
    if datos.limite and datos.limite > 0:
        presupuesto_creado = crear_presupuesto(
            espacio,
            PresupuestoCreate(nombre=nombre, categoria=nombre, limite=datos.limite),
        )
    return {
        "categoria": nombre,
        "presupuesto": presupuesto_creado,
        "categorias": list(espacio.categorias),
    }


def eliminar_categoria(espacio: EspacioFinanciero, nombre: str) -> dict:
    objetivo = next((c for c in espacio.categorias if c.lower() == nombre.strip().lower()), None)
    if objetivo is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Categoría no encontrada.")
    espacio.categorias = [c for c in espacio.categorias if c != objetivo]
    return {"mensaje": f"Categoría '{objetivo}' eliminada.", "categorias": list(espacio.categorias)}
