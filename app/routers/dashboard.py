"""Router del dashboard principal (VistaInicio)."""

from fastapi import APIRouter, Depends

from app.core.dependencias import obtener_espacio_actual
from app.models.entidades import EspacioFinanciero
from app.schemas.dashboard import DashboardOut
from app.services import dashboard_service

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("", response_model=DashboardOut, summary="Resumen general del panel financiero")
def obtener_dashboard(espacio: EspacioFinanciero = Depends(obtener_espacio_actual)):
    return dashboard_service.obtener_dashboard(espacio)
