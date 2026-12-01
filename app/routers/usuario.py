"""Router del perfil de usuario."""

from fastapi import APIRouter, Depends, File, UploadFile

from app.core.dependencias import obtener_espacio_actual
from app.models.entidades import EspacioFinanciero
from app.schemas.usuario import PerfilUsuarioOut, PerfilUsuarioUpdate
from app.services import usuario_service

router = APIRouter(prefix="/usuario", tags=["Usuario"])


@router.get("/perfil", response_model=PerfilUsuarioOut, summary="Consultar mi perfil")
def obtener_perfil(espacio: EspacioFinanciero = Depends(obtener_espacio_actual)):
    return usuario_service.obtener_perfil(espacio)


@router.put("/perfil", response_model=PerfilUsuarioOut, summary="Editar perfil")
def actualizar_perfil(
    datos: PerfilUsuarioUpdate,
    espacio: EspacioFinanciero = Depends(obtener_espacio_actual),
):
    return usuario_service.actualizar_perfil(espacio, datos)


@router.post("/foto", response_model=PerfilUsuarioOut, summary="Actualizar fotografía de perfil")
async def subir_foto(
    archivo: UploadFile = File(...),
    espacio: EspacioFinanciero = Depends(obtener_espacio_actual),
):
    contenido = await archivo.read()
    return usuario_service.registrar_foto_perfil(
        espacio,
        nombre_archivo=archivo.filename or "foto.png",
        tamano_bytes=len(contenido),
    )
