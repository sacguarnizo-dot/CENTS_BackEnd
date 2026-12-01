"""Router de configuración, preferencias, notificaciones, seguridad y privacidad."""

from fastapi import APIRouter, Depends

from app.core.dependencias import obtener_espacio_actual
from app.models.entidades import EspacioFinanciero
from app.schemas.configuracion import (
    ConfiguracionCompletaOut,
    NotificacionesConfig,
    NotificacionesUpdate,
    PreferenciasUpdate,
    PrivacidadOut,
    SeguridadConfig,
    SeguridadUpdate,
)
from app.services import configuracion_service

router = APIRouter(prefix="/configuracion", tags=["Configuración"])


@router.get("", response_model=ConfiguracionCompletaOut, summary="Obtener configuración completa")
def obtener_configuracion(espacio: EspacioFinanciero = Depends(obtener_espacio_actual)):
    return configuracion_service.obtener_configuracion(espacio)


@router.put("/preferencias", response_model=ConfiguracionCompletaOut, summary="Actualizar moneda, idioma y tema")
def actualizar_preferencias(
    datos: PreferenciasUpdate,
    espacio: EspacioFinanciero = Depends(obtener_espacio_actual),
):
    return configuracion_service.actualizar_preferencias(espacio, datos)


@router.put("/notificaciones", response_model=NotificacionesConfig, summary="Actualizar notificaciones")
def actualizar_notificaciones(
    datos: NotificacionesUpdate,
    espacio: EspacioFinanciero = Depends(obtener_espacio_actual),
):
    return configuracion_service.actualizar_notificaciones(espacio, datos)


@router.put("/seguridad", response_model=SeguridadConfig, summary="Actualizar verificación en dos pasos y alertas")
def actualizar_seguridad(
    datos: SeguridadUpdate,
    espacio: EspacioFinanciero = Depends(obtener_espacio_actual),
):
    return configuracion_service.actualizar_seguridad(espacio, datos)


@router.get("/privacidad", response_model=PrivacidadOut, summary="Términos y política de privacidad")
def obtener_privacidad():
    return configuracion_service.obtener_privacidad()
