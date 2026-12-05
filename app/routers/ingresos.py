"""Router de ingresos."""

from typing import Literal, Optional
from fastapi import APIRouter, Depends, Query, status

from app.core.dependencias import obtener_espacio_actual
from app.models.entidades import EspacioFinanciero
from app.routers import respuesta_csv, respuesta_pdf
from app.schemas.ingreso import (
    IngresoCreate,
    IngresoOut,
    IngresosPaginadosOut,
    IngresoUpdate,
    ResumenIngresosOut,
)
from app.services import ingreso_service

router = APIRouter(prefix="/ingresos", tags=["Ingresos"])


@router.get("/resumen", response_model=ResumenIngresosOut, summary="Métricas KPI de ingresos")
def resumen_ingresos(espacio: EspacioFinanciero = Depends(obtener_espacio_actual)):
    return ingreso_service.obtener_resumen_ingresos(espacio)


@router.get("", response_model=IngresosPaginadosOut, summary="Listar ingresos con filtros y paginación")
def listar_ingresos(
    busqueda: Optional[str] = Query(default=None),
    mes: Optional[str] = Query(default=None, description="Mes en formato AAAA-MM (ej. 2026-11)"),
    categoria: Optional[str] = Query(default=None),
    metodo: Optional[str] = Query(default=None),
    pagina: int = Query(default=1, ge=1),
    tamano: int = Query(default=7, ge=1, le=100),
    espacio: EspacioFinanciero = Depends(obtener_espacio_actual),
):
    return ingreso_service.listar_ingresos(espacio, busqueda, mes, categoria, metodo, pagina, tamano)


@router.get("/exportar", summary="Exportar historial de ingresos en CSV o PDF")
def exportar_ingresos(
    formato: Literal["csv", "pdf"] = Query(default="csv", description="Formato de exportación: csv o pdf"),
    busqueda: Optional[str] = Query(default=None),
    mes: Optional[str] = Query(default=None),
    categoria: Optional[str] = Query(default=None),
    metodo: Optional[str] = Query(default=None),
    espacio: EspacioFinanciero = Depends(obtener_espacio_actual),
):
    if formato == "pdf":
        pdf_bytes = ingreso_service.exportar_ingresos_pdf(espacio, busqueda, mes, categoria, metodo)
        return respuesta_pdf(pdf_bytes, "historial_ingresos.pdf")
    csv_texto = ingreso_service.exportar_ingresos_csv(espacio, busqueda, mes, categoria, metodo)
    return respuesta_csv(csv_texto, "historial_ingresos.csv")


@router.get("/{ingreso_id}", response_model=IngresoOut, summary="Obtener un ingreso por ID")
def obtener_ingreso(ingreso_id: int, espacio: EspacioFinanciero = Depends(obtener_espacio_actual)):
    return ingreso_service.obtener_ingreso(espacio, ingreso_id)


@router.post("", response_model=IngresoOut, status_code=status.HTTP_201_CREATED, summary="Registrar nuevo ingreso")
def crear_ingreso(datos: IngresoCreate, espacio: EspacioFinanciero = Depends(obtener_espacio_actual)):
    return ingreso_service.crear_ingreso(espacio, datos)


@router.put("/{ingreso_id}", response_model=IngresoOut, summary="Editar un ingreso")
def actualizar_ingreso(
    ingreso_id: int,
    datos: IngresoUpdate,
    espacio: EspacioFinanciero = Depends(obtener_espacio_actual),
):
    return ingreso_service.actualizar_ingreso(espacio, ingreso_id, datos)


@router.delete("/{ingreso_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Eliminar un ingreso")
def eliminar_ingreso(ingreso_id: int, espacio: EspacioFinanciero = Depends(obtener_espacio_actual)):
    ingreso_service.eliminar_ingreso(espacio, ingreso_id)
