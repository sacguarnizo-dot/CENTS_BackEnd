"""Servicio de inversiones: Renta Fija y Renta Variable con filtros compartidos y exportación."""

from datetime import date
from typing import List, Optional, Tuple
from fastapi import HTTPException, status

from app.core.utilidades import (
    fecha_orden,
    formatear_fecha,
    generar_csv,
    generar_pdf_secciones,
    mes_de,
    normalizar_fecha,
    paginar,
    parsear_filtro_mes,
)
from app.models.entidades import EspacioFinanciero
from app.repositories.memoria import repositorio
from app.schemas.inversion import (
    InversionFijaCreate,
    InversionFijaUpdate,
    InversionVariableCreate,
    InversionVariableUpdate,
)


def _validar_fecha_o_hoy(fecha_str: Optional[str]) -> str:
    if not fecha_str:
        return formatear_fecha(date.today())
    try:
        return normalizar_fecha(fecha_str)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc


def _normalizar_tasa(tasa: str) -> str:
    t = tasa.strip()
    return t if t.endswith("%") else f"{t}%"


def _pasa_filtros(
    item: dict,
    campos_busqueda: Tuple[str, ...],
    entidad_item: str,
    busqueda: Optional[str],
    clave_mes: Optional[Tuple[int, int]],
    entidad: Optional[str],
    monto_min: Optional[float],
    monto_max: Optional[float],
) -> bool:
    q = (busqueda or "").strip().lower()
    if q and not any(q in str(item.get(c, "")).lower() for c in campos_busqueda):
        return False
    if clave_mes is not None and mes_de(item["fecha"]) != clave_mes:
        return False
    if entidad is not None and entidad_item.lower() != entidad.strip().lower():
        return False
    if monto_min is not None and item["monto"] < monto_min:
        return False
    if monto_max is not None and item["monto"] >= monto_max:
        return False
    return True


def _filtrar_ambas(
    espacio: EspacioFinanciero,
    busqueda: Optional[str],
    mes: Optional[str],
    entidad: Optional[str],
    monto_min: Optional[float],
    monto_max: Optional[float],
) -> Tuple[List[dict], List[dict]]:
    try:
        clave_mes = parsear_filtro_mes(mes)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    fija = [
        i for i in espacio.inversiones_renta_fija
        if _pasa_filtros(i, ("descripcion", "entidad"), i["entidad"], busqueda, clave_mes, entidad, monto_min, monto_max)
    ]
    variable = [
        i for i in espacio.inversiones_renta_variable
        if _pasa_filtros(i, ("accion", "broker"), i["broker"], busqueda, clave_mes, entidad, monto_min, monto_max)
    ]
    fija.sort(key=lambda r: (fecha_orden(r["fecha"]), r["id"]), reverse=True)
    variable.sort(key=lambda r: (fecha_orden(r["fecha"]), r["id"]), reverse=True)
    return fija, variable


def listar_inversiones(
    espacio: EspacioFinanciero,
    busqueda: Optional[str] = None,
    mes: Optional[str] = None,
    entidad: Optional[str] = None,
    monto_min: Optional[float] = None,
    monto_max: Optional[float] = None,
    pagina_fija: int = 1,
    tamano_fija: int = 5,
    pagina_variable: int = 1,
    tamano_variable: int = 5,
) -> dict:
    fija, variable = _filtrar_ambas(espacio, busqueda, mes, entidad, monto_min, monto_max)
    entidades = {i["entidad"] for i in espacio.inversiones_renta_fija} | {
        i["broker"] for i in espacio.inversiones_renta_variable
    }
    return {
        "renta_fija": paginar(fija, pagina_fija, tamano_fija),
        "renta_variable": paginar(variable, pagina_variable, tamano_variable),
        "entidades_disponibles": sorted(entidades, key=str.lower),
        "total_invertido_fija": round(sum(i["monto"] for i in fija), 2),
        "total_invertido_variable": round(sum(i["costo_total"] for i in variable), 2),
    }


def crear_inversion_fija(espacio: EspacioFinanciero, datos: InversionFijaCreate) -> dict:
    nuevo = {
        "id": repositorio.siguiente_id(espacio, "renta_fija"),
        "fecha": _validar_fecha_o_hoy(datos.fecha),
        "descripcion": datos.descripcion.strip(),
        "entidad": datos.entidad.strip(),
        "tasa": _normalizar_tasa(datos.tasa),
        "dias": str(datos.dias),
        "monto": round(float(datos.monto), 2),
    }
    espacio.inversiones_renta_fija.insert(0, nuevo)
    return nuevo


def actualizar_inversion_fija(espacio: EspacioFinanciero, inversion_id: int, datos: InversionFijaUpdate) -> dict:
    registro = next((i for i in espacio.inversiones_renta_fija if i["id"] == inversion_id), None)
    if registro is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Inversión de renta fija no encontrada.")

    cambios = datos.model_dump(exclude_none=True)
    if "fecha" in cambios:
        registro["fecha"] = _validar_fecha_o_hoy(cambios["fecha"])
    if "descripcion" in cambios:
        registro["descripcion"] = cambios["descripcion"].strip()
    if "entidad" in cambios:
        registro["entidad"] = cambios["entidad"].strip()
    if "tasa" in cambios:
        registro["tasa"] = _normalizar_tasa(cambios["tasa"])
    if "dias" in cambios:
        registro["dias"] = str(cambios["dias"])
    if "monto" in cambios:
        registro["monto"] = round(float(cambios["monto"]), 2)
    return registro


def eliminar_inversion_fija(espacio: EspacioFinanciero, inversion_id: int) -> None:
    antes = len(espacio.inversiones_renta_fija)
    espacio.inversiones_renta_fija = [i for i in espacio.inversiones_renta_fija if i["id"] != inversion_id]
    if len(espacio.inversiones_renta_fija) == antes:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Inversión de renta fija no encontrada.")


def crear_inversion_variable(espacio: EspacioFinanciero, datos: InversionVariableCreate) -> dict:
    monto = round(datos.monto if datos.monto is not None else datos.costo * datos.cantidad, 2)
    comision = round(float(datos.comision), 2)
    costo_total = round(datos.costo_total if datos.costo_total is not None else monto + comision, 2)

    nuevo = {
        "id": repositorio.siguiente_id(espacio, "renta_variable"),
        "fecha": _validar_fecha_o_hoy(datos.fecha),
        "accion": datos.accion.strip(),
        "broker": datos.broker.strip(),
        "costo": round(float(datos.costo), 2),
        "cantidad": int(datos.cantidad),
        "monto": monto,
        "comision": comision,
        "costo_total": costo_total,
    }
    espacio.inversiones_renta_variable.insert(0, nuevo)
    return nuevo


def actualizar_inversion_variable(espacio: EspacioFinanciero, inversion_id: int, datos: InversionVariableUpdate) -> dict:
    registro = next((i for i in espacio.inversiones_renta_variable if i["id"] == inversion_id), None)
    if registro is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Inversión de renta variable no encontrada.")

    cambios = datos.model_dump(exclude_none=True)
    if "fecha" in cambios:
        registro["fecha"] = _validar_fecha_o_hoy(cambios["fecha"])
    if "accion" in cambios:
        registro["accion"] = cambios["accion"].strip()
    if "broker" in cambios:
        registro["broker"] = cambios["broker"].strip()
    if "costo" in cambios:
        registro["costo"] = round(float(cambios["costo"]), 2)
    if "cantidad" in cambios:
        registro["cantidad"] = int(cambios["cantidad"])
    if "monto" in cambios:
        registro["monto"] = round(float(cambios["monto"]), 2)
    if "comision" in cambios:
        registro["comision"] = round(float(cambios["comision"]), 2)
    if "costo_total" in cambios:
        registro["costo_total"] = round(float(cambios["costo_total"]), 2)
    return registro


def eliminar_inversion_variable(espacio: EspacioFinanciero, inversion_id: int) -> None:
    antes = len(espacio.inversiones_renta_variable)
    espacio.inversiones_renta_variable = [i for i in espacio.inversiones_renta_variable if i["id"] != inversion_id]
    if len(espacio.inversiones_renta_variable) == antes:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Inversión de renta variable no encontrada.")


def exportar_inversiones_csv(
    espacio: EspacioFinanciero,
    busqueda: Optional[str] = None,
    mes: Optional[str] = None,
    entidad: Optional[str] = None,
    monto_min: Optional[float] = None,
    monto_max: Optional[float] = None,
) -> str:
    fija, variable = _filtrar_ambas(espacio, busqueda, mes, entidad, monto_min, monto_max)
    filas = []
    for i in fija:
        filas.append([
            "Renta Fija", i["id"], i["fecha"], i["descripcion"], i["entidad"],
            i["tasa"], i["dias"], "", "", f"{i['monto']:.2f}", "0.00", f"{i['monto']:.2f}",
        ])
    for i in variable:
        filas.append([
            "Renta Variable", i["id"], i["fecha"], i["accion"], i["broker"],
            "", "", f"{i['costo']:.2f}", i["cantidad"], f"{i['monto']:.2f}",
            f"{i['comision']:.2f}", f"{i['costo_total']:.2f}",
        ])
    return generar_csv(
        ["Tipo", "ID", "Fecha", "Concepto / Acción", "Entidad / Broker", "Tasa", "Días", "Costo Unit.", "Cantidad", "Monto", "Comisión", "Costo Total"],
        filas,
    )


def exportar_inversiones_pdf(
    espacio: EspacioFinanciero,
    busqueda: Optional[str] = None,
    mes: Optional[str] = None,
    entidad: Optional[str] = None,
    monto_min: Optional[float] = None,
    monto_max: Optional[float] = None,
) -> bytes:
    fija, variable = _filtrar_ambas(espacio, busqueda, mes, entidad, monto_min, monto_max)
    total_fija = sum(i["monto"] for i in fija)
    total_var = sum(i["costo_total"] for i in variable)
    return generar_pdf_secciones(
        titulo="CENTS - Historial de Inversiones",
        subtitulo="Portafolio de Renta Fija y Renta Variable",
        resumen=[
            ("Renta Fija", f"{len(fija)} movs. ($ {total_fija:,.2f})"),
            ("Renta Variable", f"{len(variable)} movs. ($ {total_var:,.2f})"),
        ],
        secciones=[
            {
                "titulo": "Inversiones de Renta Fija",
                "columnas": [
                    ("FECHA", 90, "left", 14),
                    ("DESCRIPCIÓN", 220, "left", 38),
                    ("ENTIDAD", 190, "left", 30),
                    ("TASA", 75, "left", 12),
                    ("DÍAS", 70, "left", 10),
                    ("MONTO", 125, "right", 18),
                ],
                "filas": [
                    [i["fecha"], i["descripcion"], i["entidad"], i["tasa"], str(i["dias"]), f"$ {i['monto']:,.2f}"]
                    for i in fija
                ],
            },
            {
                "titulo": "Inversiones de Renta Variable",
                "columnas": [
                    ("FECHA", 82, "left", 14),
                    ("ACCIÓN", 198, "left", 32),
                    ("BROKER", 105, "left", 16),
                    ("COSTO", 65, "right", 10),
                    ("CANT", 50, "right", 8),
                    ("MONTO", 90, "right", 14),
                    ("COMISIÓN", 80, "right", 12),
                    ("TOTAL", 100, "right", 14),
                ],
                "filas": [
                    [
                        i["fecha"],
                        i["accion"],
                        i["broker"],
                        f"${i['costo']:.2f}",
                        str(i["cantidad"]),
                        f"${i['monto']:,.2f}",
                        f"${i['comision']:,.2f}",
                        f"${i['costo_total']:,.2f}",
                    ]
                    for i in variable
                ],
            },
        ],
        usuario=espacio.usuario.nombre,
    )
