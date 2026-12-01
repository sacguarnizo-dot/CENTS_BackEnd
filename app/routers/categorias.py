"""Router de categorías y opciones de formularios."""

from fastapi import APIRouter, Depends, status

from app.core.dependencias import obtener_espacio_actual
from app.models.entidades import EspacioFinanciero
from app.schemas.presupuesto import CategoriaCreate, CategoriasOut
from app.services import presupuesto_service

router = APIRouter(prefix="/categorias", tags=["Categorías"])


@router.get("", response_model=CategoriasOut, summary="Listar categorías y métodos disponibles")
def listar_categorias(espacio: EspacioFinanciero = Depends(obtener_espacio_actual)):
    return presupuesto_service.listar_categorias(espacio)


@router.post("", status_code=status.HTTP_201_CREATED, summary="Crear categoría (y presupuesto opcional)")
def crear_categoria(datos: CategoriaCreate, espacio: EspacioFinanciero = Depends(obtener_espacio_actual)):
    return presupuesto_service.crear_categoria(espacio, datos)


@router.delete("/{nombre}", summary="Eliminar una categoría de gasto")
def eliminar_categoria(nombre: str, espacio: EspacioFinanciero = Depends(obtener_espacio_actual)):
    return presupuesto_service.eliminar_categoria(espacio, nombre)
