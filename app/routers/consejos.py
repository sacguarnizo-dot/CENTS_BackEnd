"""Router de consejos financieros."""

from fastapi import APIRouter, Query

from app.schemas.consejo import ConsejosOut
from app.services import dashboard_service

router = APIRouter(prefix="/consejos", tags=["Consejos"])


@router.get("", response_model=ConsejosOut, summary="Obtener consejo del día y recomendaciones")
def obtener_consejos(
    aleatorio: bool = Query(default=False, description="Si es true, devuelve un consejo aleatorio distinto"),
):
    return dashboard_service.obtener_consejos(aleatorio=aleatorio)
