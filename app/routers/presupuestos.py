"""Router de presupuestos."""

from typing import List, Optional
from fastapi import APIRouter, Depends, Query, status

from app.core.dependencias import obtener_espacio_actual
from app.models.entidades import EspacioFinanciero
from app.schemas.presupuesto import (
    AlertaPresupuestoOut,
    PresupuestoCreate,
    PresupuestoOut,
    PresupuestoUpdate,
    ResumenPresupuestosOut,
)
from app.services import presupuesto_service

router = APIRouter(prefix="/presupuestos", tags=["Presupuestos"])


@router.get("/alertas", response_model=List[AlertaPresupuestoOut], summary="Alertas activas de presupuestos cerca o excedidos")
def alertas_presupuestos(espacio: EspacioFinanciero = Depends(obtener_espacio_actual)):
    return presupuesto_service.obtener_alertas_presupuesto(espacio)


@router.get("", response_model=ResumenPresupuestosOut, summary="Listar presupuestos y métricas de control")
def listar_presupuestos(
    categoria: Optional[str] = Query(default=None, description="Filtrar tarjetas por categoría"),
    espacio: EspacioFinanciero = Depends(obtener_espacio_actual),
):
    return presupuesto_service.obtener_resumen_presupuestos(espacio, categoria)


@router.post("", response_model=PresupuestoOut, status_code=status.HTTP_201_CREATED, summary="Crear presupuesto")
def crear_presupuesto(datos: PresupuestoCreate, espacio: EspacioFinanciero = Depends(obtener_espacio_actual)):
    return presupuesto_service.crear_presupuesto(espacio, datos)


@router.put("/{presupuesto_id}", response_model=PresupuestoOut, summary="Editar límite o datos de presupuesto")
def actualizar_presupuesto(
    presupuesto_id: int,
    datos: PresupuestoUpdate,
    espacio: EspacioFinanciero = Depends(obtener_espacio_actual),
):
    return presupuesto_service.actualizar_presupuesto(espacio, presupuesto_id, datos)


@router.delete("/{presupuesto_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Eliminar presupuesto")
def eliminar_presupuesto(presupuesto_id: int, espacio: EspacioFinanciero = Depends(obtener_espacio_actual)):
    presupuesto_service.eliminar_presupuesto(espacio, presupuesto_id)
