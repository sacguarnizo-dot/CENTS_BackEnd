"""Router de gastos."""

from typing import Literal, Optional
from fastapi import APIRouter, Depends, Query, status

from app.core.dependencias import obtener_espacio_actual
from app.models.entidades import EspacioFinanciero
from app.routers import respuesta_csv, respuesta_pdf
from app.schemas.gasto import GastoCreate, GastoOut, GastosPaginadosOut, GastoUpdate
from app.services import gasto_service

router = APIRouter(prefix="/gastos", tags=["Gastos"])


@router.get("", response_model=GastosPaginadosOut, summary="Listar gastos con filtros y paginación")
def listar_gastos(
    busqueda: Optional[str] = Query(default=None, description="Texto en descripción o categoría"),
    mes: Optional[str] = Query(default=None, description="Mes en formato AAAA-MM (ej. 2026-11)"),
    categoria: Optional[str] = Query(default=None),
    metodo: Optional[str] = Query(default=None),
    pagina: int = Query(default=1, ge=1),
    tamano: int = Query(default=10, ge=1, le=100),
    espacio: EspacioFinanciero = Depends(obtener_espacio_actual),
):
    return gasto_service.listar_gastos(espacio, busqueda, mes, categoria, metodo, pagina, tamano)


@router.get("/exportar", summary="Exportar historial de gastos en CSV o PDF")
def exportar_gastos(
    formato: Literal["csv", "pdf"] = Query(default="csv", description="Formato de exportación: csv o pdf"),
    busqueda: Optional[str] = Query(default=None),
    mes: Optional[str] = Query(default=None),
    categoria: Optional[str] = Query(default=None),
    metodo: Optional[str] = Query(default=None),
    espacio: EspacioFinanciero = Depends(obtener_espacio_actual),
):
    if formato == "pdf":
        pdf_bytes = gasto_service.exportar_gastos_pdf(espacio, busqueda, mes, categoria, metodo)
        return respuesta_pdf(pdf_bytes, "historial_gastos.pdf")
    csv_texto = gasto_service.exportar_gastos_csv(espacio, busqueda, mes, categoria, metodo)
    return respuesta_csv(csv_texto, "historial_gastos.csv")


@router.get("/{gasto_id}", response_model=GastoOut, summary="Obtener un gasto por ID")
def obtener_gasto(gasto_id: int, espacio: EspacioFinanciero = Depends(obtener_espacio_actual)):
    return gasto_service.obtener_gasto(espacio, gasto_id)


@router.post("", response_model=GastoOut, status_code=status.HTTP_201_CREATED, summary="Registrar nuevo gasto")
def crear_gasto(datos: GastoCreate, espacio: EspacioFinanciero = Depends(obtener_espacio_actual)):
    return gasto_service.crear_gasto(espacio, datos)


@router.put("/{gasto_id}", response_model=GastoOut, summary="Editar un gasto")
def actualizar_gasto(
    gasto_id: int,
    datos: GastoUpdate,
    espacio: EspacioFinanciero = Depends(obtener_espacio_actual),
):
    return gasto_service.actualizar_gasto(espacio, gasto_id, datos)


@router.delete("/{gasto_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Eliminar un gasto")
def eliminar_gasto(gasto_id: int, espacio: EspacioFinanciero = Depends(obtener_espacio_actual)):
    gasto_service.eliminar_gasto(espacio, gasto_id)
