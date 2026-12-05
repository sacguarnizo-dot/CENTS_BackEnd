"""Servicio de ingresos: listado paginado, filtros, resumen, CRUD y exportación CSV."""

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
from app.models.entidades import (
    CATEGORIAS_INGRESO_DEFECTO,
    METODOS_INGRESO_DEFECTO,
    EspacioFinanciero,
)
from app.repositories.memoria import repositorio
from app.schemas.ingreso import IngresoCreate, IngresoUpdate
from app.services import filtrar_transacciones, opciones_unicas


def _validar_fecha_o_hoy(fecha_str: Optional[str]) -> str:
    if not fecha_str:
        return formatear_fecha(date.today())
    try:
        return normalizar_fecha(fecha_str)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc


def obtener_resumen_ingresos(espacio: EspacioFinanciero) -> dict:
    return {
        "total_ingresado": round(espacio.total_ingresado, 2),
        "ingreso_promedio_diario": round(espacio.ingreso_promedio_diario, 2),
        "ingreso_mes_actual": round(espacio.ingreso_mes_actual, 2),
    }


def listar_ingresos(
    espacio: EspacioFinanciero,
    busqueda: Optional[str] = None,
    mes: Optional[str] = None,
    categoria: Optional[str] = None,
    metodo: Optional[str] = None,
    pagina: int = 1,
    tamano: int = 7,
) -> dict:
    try:
        filtrados = filtrar_transacciones(
            espacio.ingresos,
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
        "resumen": obtener_resumen_ingresos(espacio),
        "categorias_disponibles": opciones_unicas(CATEGORIAS_INGRESO_DEFECTO, espacio.ingresos, "categoria"),
        "metodos_disponibles": opciones_unicas(METODOS_INGRESO_DEFECTO, espacio.ingresos, "metodo"),
    }


def obtener_ingreso(espacio: EspacioFinanciero, ingreso_id: int) -> dict:
    ingreso = next((i for i in espacio.ingresos if i["id"] == ingreso_id), None)
    if ingreso is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ingreso no encontrado.")
    return ingreso


def crear_ingreso(espacio: EspacioFinanciero, datos: IngresoCreate) -> dict:
    fecha_norm = _validar_fecha_o_hoy(datos.fecha)
    monto = round(float(datos.monto), 2)
    nuevo = {
        "id": repositorio.siguiente_id(espacio, "ingreso"),
        "fecha": fecha_norm,
        "descripcion": datos.descripcion.strip(),
        "categoria": datos.categoria.strip(),
        "metodo": datos.metodo.strip(),
        "monto": monto,
        "notas": (datos.notas or "").strip(),
        "comprobante": datos.comprobante,
    }
    espacio.ingresos.insert(0, nuevo)
    espacio.total_ingresado = round(espacio.total_ingresado + monto, 2)
    espacio.ingreso_mes_actual = round(espacio.ingreso_mes_actual + monto, 2)
    return nuevo


def actualizar_ingreso(espacio: EspacioFinanciero, ingreso_id: int, datos: IngresoUpdate) -> dict:
    viejo = obtener_ingreso(espacio, ingreso_id)
    cambios = datos.model_dump(exclude_none=True)

    nueva_fecha = _validar_fecha_o_hoy(cambios["fecha"]) if "fecha" in cambios else viejo["fecha"]
    nuevo_monto = round(float(cambios["monto"]), 2) if "monto" in cambios else viejo["monto"]

    if en_mes_actual(viejo["fecha"]):
        espacio.total_ingresado = round(max(0.0, espacio.total_ingresado - viejo["monto"]), 2)
        espacio.ingreso_mes_actual = round(max(0.0, espacio.ingreso_mes_actual - viejo["monto"]), 2)

    if en_mes_actual(nueva_fecha):
        espacio.total_ingresado = round(espacio.total_ingresado + nuevo_monto, 2)
        espacio.ingreso_mes_actual = round(espacio.ingreso_mes_actual + nuevo_monto, 2)

    viejo.update({
        "fecha": nueva_fecha,
        "descripcion": cambios.get("descripcion", viejo["descripcion"]).strip(),
        "categoria": cambios.get("categoria", viejo["categoria"]).strip(),
        "metodo": cambios.get("metodo", viejo["metodo"]).strip(),
        "monto": nuevo_monto,
        "notas": cambios.get("notas", viejo.get("notas", "")).strip(),
        "comprobante": cambios.get("comprobante", viejo.get("comprobante")),
    })
    return viejo


def eliminar_ingreso(espacio: EspacioFinanciero, ingreso_id: int) -> None:
    viejo = obtener_ingreso(espacio, ingreso_id)
    espacio.ingresos = [i for i in espacio.ingresos if i["id"] != ingreso_id]
    if en_mes_actual(viejo["fecha"]):
        espacio.total_ingresado = round(max(0.0, espacio.total_ingresado - viejo["monto"]), 2)
        espacio.ingreso_mes_actual = round(max(0.0, espacio.ingreso_mes_actual - viejo["monto"]), 2)


def exportar_ingresos_csv(
    espacio: EspacioFinanciero,
    busqueda: Optional[str] = None,
    mes: Optional[str] = None,
    categoria: Optional[str] = None,
    metodo: Optional[str] = None,
) -> str:
    try:
        registros = filtrar_transacciones(
            espacio.ingresos,
            busqueda=busqueda,
            mes=mes,
            categoria=categoria,
            metodo=metodo,
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    filas = [
        [i["id"], i["fecha"], i["descripcion"], i["categoria"], i["metodo"], f"{i['monto']:.2f}", i.get("notas", "")]
        for i in registros
    ]
    return generar_csv(["ID", "Fecha", "Descripción", "Categoría", "Método", "Monto", "Notas"], filas)


def exportar_ingresos_pdf(
    espacio: EspacioFinanciero,
    busqueda: Optional[str] = None,
    mes: Optional[str] = None,
    categoria: Optional[str] = None,
    metodo: Optional[str] = None,
) -> bytes:
    try:
        registros = filtrar_transacciones(
            espacio.ingresos,
            busqueda=busqueda,
            mes=mes,
            categoria=categoria,
            metodo=metodo,
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    total_monto = sum(i["monto"] for i in registros)
    return generar_pdf_secciones(
        titulo="CENTS - Historial de Ingresos",
        subtitulo="Reporte de ingresos filtrados",
        resumen=[
            ("Ingresos exportados", str(len(registros))),
            ("Total acumulado", f"$ {total_monto:,.2f}"),
        ],
        secciones=[
            {
                "titulo": "Detalle de ingresos",
                "columnas": [
                    ("FECHA", 95, "left", 14),
                    ("DESCRIPCIÓN", 275, "left", 46),
                    ("CATEGORÍA", 145, "left", 24),
                    ("MÉTODO", 130, "left", 20),
                    ("MONTO", 125, "right", 18),
                ],
                "filas": [
                    [i["fecha"], i["descripcion"], i["categoria"], i["metodo"], f"$ {i['monto']:,.2f}"]
                    for i in registros
                ],
            }
        ],
        usuario=espacio.usuario.nombre,
    )
