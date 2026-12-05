"""Router de inversiones (Renta Fija y Renta Variable)."""

from typing import Literal, Optional
from fastapi import APIRouter, Depends, Query, status

from app.core.dependencias import obtener_espacio_actual
from app.models.entidades import EspacioFinanciero
from app.routers import respuesta_csv, respuesta_pdf
from app.schemas.inversion import (
    InversionesDashboardOut,
    InversionFijaCreate,
    InversionFijaOut,
    InversionFijaUpdate,
    InversionVariableCreate,
    InversionVariableOut,
    InversionVariableUpdate,
)
from app.services import inversion_service

router = APIRouter(prefix="/inversiones", tags=["Inversiones"])


@router.get("", response_model=InversionesDashboardOut, summary="Listar inversiones de Renta Fija y Variable")
def listar_inversiones(
    busqueda: Optional[str] = Query(default=None),
    mes: Optional[str] = Query(default=None, description="Mes en formato AAAA-MM"),
    entidad: Optional[str] = Query(default=None, description="Entidad financiera o broker"),
    monto_min: Optional[float] = Query(default=None, ge=0),
    monto_max: Optional[float] = Query(default=None, gt=0),
    pagina_fija: int = Query(default=1, ge=1),
    tamano_fija: int = Query(default=5, ge=1, le=100),
    pagina_variable: int = Query(default=1, ge=1),
    tamano_variable: int = Query(default=5, ge=1, le=100),
    espacio: EspacioFinanciero = Depends(obtener_espacio_actual),
):
    return inversion_service.listar_inversiones(
        espacio,
        busqueda=busqueda,
        mes=mes,
        entidad=entidad,
        monto_min=monto_min,
        monto_max=monto_max,
        pagina_fija=pagina_fija,
        tamano_fija=tamano_fija,
        pagina_variable=pagina_variable,
        tamano_variable=tamano_variable,
    )


@router.get("/exportar", summary="Exportar historial de inversiones en CSV o PDF")
def exportar_inversiones(
    formato: Literal["csv", "pdf"] = Query(default="csv", description="Formato de exportación: csv o pdf"),
    busqueda: Optional[str] = Query(default=None),
    mes: Optional[str] = Query(default=None),
    entidad: Optional[str] = Query(default=None),
    monto_min: Optional[float] = Query(default=None, ge=0),
    monto_max: Optional[float] = Query(default=None, gt=0),
    espacio: EspacioFinanciero = Depends(obtener_espacio_actual),
):
    if formato == "pdf":
        pdf_bytes = inversion_service.exportar_inversiones_pdf(
            espacio, busqueda, mes, entidad, monto_min, monto_max
        )
        return respuesta_pdf(pdf_bytes, "historial_inversiones.pdf")
    csv_texto = inversion_service.exportar_inversiones_csv(
        espacio, busqueda, mes, entidad, monto_min, monto_max
    )
    return respuesta_csv(csv_texto, "historial_inversiones.csv")


@router.post("/renta-fija", response_model=InversionFijaOut, status_code=status.HTTP_201_CREATED, summary="Registrar inversión de renta fija")
def crear_inversion_fija(
    datos: InversionFijaCreate,
    espacio: EspacioFinanciero = Depends(obtener_espacio_actual),
):
    return inversion_service.crear_inversion_fija(espacio, datos)


@router.put("/renta-fija/{inversion_id}", response_model=InversionFijaOut, summary="Editar inversión de renta fija")
def actualizar_inversion_fija(
    inversion_id: int,
    datos: InversionFijaUpdate,
    espacio: EspacioFinanciero = Depends(obtener_espacio_actual),
):
    return inversion_service.actualizar_inversion_fija(espacio, inversion_id, datos)


@router.delete("/renta-fija/{inversion_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Eliminar inversión de renta fija")
def eliminar_inversion_fija(inversion_id: int, espacio: EspacioFinanciero = Depends(obtener_espacio_actual)):
    inversion_service.eliminar_inversion_fija(espacio, inversion_id)


@router.post("/renta-variable", response_model=InversionVariableOut, status_code=status.HTTP_201_CREATED, summary="Registrar inversión de renta variable")
def crear_inversion_variable(
    datos: InversionVariableCreate,
    espacio: EspacioFinanciero = Depends(obtener_espacio_actual),
):
    return inversion_service.crear_inversion_variable(espacio, datos)


@router.put("/renta-variable/{inversion_id}", response_model=InversionVariableOut, summary="Editar inversión de renta variable")
def actualizar_inversion_variable(
    inversion_id: int,
    datos: InversionVariableUpdate,
    espacio: EspacioFinanciero = Depends(obtener_espacio_actual),
):
    return inversion_service.actualizar_inversion_variable(espacio, inversion_id, datos)


@router.delete("/renta-variable/{inversion_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Eliminar inversión de renta variable")
def eliminar_inversion_variable(inversion_id: int, espacio: EspacioFinanciero = Depends(obtener_espacio_actual)):
    inversion_service.eliminar_inversion_variable(espacio, inversion_id)
