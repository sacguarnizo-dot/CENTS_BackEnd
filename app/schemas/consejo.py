"""Schemas para consejos financieros."""

from typing import List
from pydantic import BaseModel


class ConsejoItem(BaseModel):
    titulo: str
    descripcion: str
    icono: str
    modulo: str = "CENTS"


class ConsejosOut(BaseModel):
    consejo_del_dia: ConsejoItem
    recomendaciones: List[ConsejoItem]
