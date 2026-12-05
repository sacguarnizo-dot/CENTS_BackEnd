"""Servicio de gastos: listado paginado, filtros, CRUD y exportación CSV."""

from datetime import date
from typing import Optional
from fastapi import HTTPException, status

from app.core.utilidades import (
    en_mes_actual,
    formatear_fecha,
    generar_csv,
    generar_pdf_secciones,
    normalizar_fecha,
    paginar,
)
from app.models.entidades import EspacioFinanciero, METODOS_GASTO_DEFECTO
from app.repositories.memoria import repositorio
from app.schemas.gasto import GastoCreate, GastoUpdate
from app.services import filtrar_transacciones, opciones_unicas
from app.services.presupuesto_service import evaluar_alerta_presupuesto, recalcular_presupuesto_categoria


def _validar_fecha_o_hoy(fecha_str: Optional[str]) -> str:
    if not fecha_str:
        return formatear_fecha(date.today())
    try:
        return normalizar_fecha(fecha_str)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc


def listar_gastos(
    espacio: EspacioFinanciero,
    busqueda: Optional[str] = None,
    mes: Optional[str] = None,
    categoria: Optional[str] = None,
    metodo: Optional[str] = None,
    pagina: int = 1,
    tamano: int = 10,
) -> dict:
    try:
        filtrados = filtrar_transacciones(
            espacio.gastos,
            busqueda=busqueda,
            mes=mes,
            categoria=categoria,
            metodo=metodo,
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    paginado = paginar(filtrados, pagina, tamano)
    return {
        **paginado,
        "total_monto_filtrado": round(sum(g["monto"] for g in filtrados), 2),
        "categorias_disponibles": opciones_unicas(espacio.categorias, espacio.gastos, "categoria"),
        "metodos_disponibles": opciones_unicas(METODOS_GASTO_DEFECTO, espacio.gastos, "metodo"),
    }


def obtener_gasto(espacio: EspacioFinanciero, gasto_id: int) -> dict:
    gasto = next((g for g in espacio.gastos if g["id"] == gasto_id), None)
    if gasto is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Gasto no encontrado.")
    return gasto


def crear_gasto(espacio: EspacioFinanciero, datos: GastoCreate) -> dict:
    fecha_norm = _validar_fecha_o_hoy(datos.fecha)
    monto = round(float(datos.monto), 2)
    categoria = datos.categoria.strip()
    if not any(c.lower() == categoria.lower() for c in espacio.categorias):
        espacio.categorias.append(categoria)

    nuevo = {
        "id": repositorio.siguiente_id(espacio, "gasto"),
        "fecha": fecha_norm,
        "descripcion": datos.descripcion.strip(),
        "categoria": categoria,
        "metodo": datos.metodo.strip(),
        "monto": monto,
        "notas": (datos.notas or "").strip(),
        "comprobante": datos.comprobante,
    }
    espacio.gastos.insert(0, nuevo)
    espacio.total_gastado = round(espacio.total_gastado + monto, 2)
    recalcular_presupuesto_categoria(espacio, categoria, monto)
    respuesta = dict(nuevo)
    respuesta["alerta_presupuesto"] = evaluar_alerta_presupuesto(espacio, categoria)
    return respuesta


def actualizar_gasto(espacio: EspacioFinanciero, gasto_id: int, datos: GastoUpdate) -> dict:
    viejo = obtener_gasto(espacio, gasto_id)
    cambios = datos.model_dump(exclude_none=True)

    nueva_fecha = _validar_fecha_o_hoy(cambios["fecha"]) if "fecha" in cambios else viejo["fecha"]
    nuevo_monto = round(float(cambios["monto"]), 2) if "monto" in cambios else viejo["monto"]
    nueva_categoria = cambios.get("categoria", viejo["categoria"]).strip()

    if en_mes_actual(viejo["fecha"]):
        espacio.total_gastado = round(max(0.0, espacio.total_gastado - viejo["monto"]), 2)
        recalcular_presupuesto_categoria(espacio, viejo["categoria"], -viejo["monto"])

    if en_mes_actual(nueva_fecha):
        espacio.total_gastado = round(espacio.total_gastado + nuevo_monto, 2)
        recalcular_presupuesto_categoria(espacio, nueva_categoria, nuevo_monto)

    viejo.update({
        "fecha": nueva_fecha,
        "descripcion": cambios.get("descripcion", viejo["descripcion"]).strip(),
        "categoria": nueva_categoria,
        "metodo": cambios.get("metodo", viejo["metodo"]).strip(),
        "monto": nuevo_monto,
        "notas": cambios.get("notas", viejo.get("notas", "")).strip(),
        "comprobante": cambios.get("comprobante", viejo.get("comprobante")),
    })
    respuesta = dict(viejo)
    respuesta["alerta_presupuesto"] = (
        evaluar_alerta_presupuesto(espacio, nueva_categoria) if en_mes_actual(nueva_fecha) else None
    )
    return respuesta


def eliminar_gasto(espacio: EspacioFinanciero, gasto_id: int) -> None:
    viejo = obtener_gasto(espacio, gasto_id)
    espacio.gastos = [g for g in espacio.gastos if g["id"] != gasto_id]
    if en_mes_actual(viejo["fecha"]):
        espacio.total_gastado = round(max(0.0, espacio.total_gastado - viejo["monto"]), 2)
        recalcular_presupuesto_categoria(espacio, viejo["categoria"], -viejo["monto"])


def exportar_gastos_csv(
    espacio: EspacioFinanciero,
    busqueda: Optional[str] = None,
    mes: Optional[str] = None,
    categoria: Optional[str] = None,
    metodo: Optional[str] = None,
) -> str:
    try:
        registros = filtrar_transacciones(
            espacio.gastos,
            busqueda=busqueda,
            mes=mes,
            categoria=categoria,
            metodo=metodo,
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    filas = [
        [g["id"], g["fecha"], g["descripcion"], g["categoria"], g["metodo"], f"{g['monto']:.2f}", g.get("notas", "")]
        for g in registros
    ]
    return generar_csv(["ID", "Fecha", "Descripción", "Categoría", "Método", "Monto", "Notas"], filas)


def exportar_gastos_pdf(
    espacio: EspacioFinanciero,
    busqueda: Optional[str] = None,
    mes: Optional[str] = None,
    categoria: Optional[str] = None,
    metodo: Optional[str] = None,
) -> bytes:
    try:
        registros = filtrar_transacciones(
            espacio.gastos,
            busqueda=busqueda,
            mes=mes,
            categoria=categoria,
            metodo=metodo,
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    total_monto = sum(g["monto"] for g in registros)
    return generar_pdf_secciones(
        titulo="CENTS - Historial de Gastos",
        subtitulo="Reporte de movimientos filtrados",
        resumen=[
            ("Movimientos exportados", str(len(registros))),
            ("Total acumulado", f"$ {total_monto:,.2f}"),
        ],
        secciones=[
            {
                "titulo": "Detalle de gastos",
                "columnas": [
                    ("FECHA", 95, "left", 14),
                    ("DESCRIPCIÓN", 275, "left", 46),
                    ("CATEGORÍA", 145, "left", 24),
                    ("MÉTODO", 130, "left", 20),
                    ("MONTO", 125, "right", 18),
                ],
                "filas": [
                    [g["fecha"], g["descripcion"], g["categoria"], g["metodo"], f"$ {g['monto']:,.2f}"]
                    for g in registros
                ],
            }
        ],
        usuario=espacio.usuario.nombre,
    )
