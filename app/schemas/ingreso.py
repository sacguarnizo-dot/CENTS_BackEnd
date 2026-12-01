"""Schemas para ingresos."""

from typing import List, Optional
from pydantic import BaseModel, Field


class IngresoBase(BaseModel):
    descripcion: str = Field(..., min_length=1, max_length=200, examples=["Salario quincenal"])
    monto: float = Field(..., gt=0, examples=[520.00])
    categoria: str = Field(default="Salario", min_length=1, max_length=60)
    metodo: str = Field(default="Transferencia", min_length=1, max_length=40)
    fecha: Optional[str] = Field(default=None, examples=["03/11/2026"])
    notas: Optional[str] = Field(default="", max_length=500)
    comprobante: Optional[str] = Field(default=None, max_length=255)


class IngresoCreate(IngresoBase):
    pass


class IngresoUpdate(BaseModel):
    descripcion: Optional[str] = Field(default=None, min_length=1, max_length=200)
    monto: Optional[float] = Field(default=None, gt=0)
    categoria: Optional[str] = Field(default=None, min_length=1, max_length=60)
    metodo: Optional[str] = Field(default=None, min_length=1, max_length=40)
    fecha: Optional[str] = Field(default=None)
    notas: Optional[str] = Field(default=None, max_length=500)
    comprobante: Optional[str] = Field(default=None, max_length=255)


class IngresoOut(BaseModel):
    id: int
    fecha: str
    descripcion: str
    categoria: str
    metodo: str
    monto: float
    notas: str = ""
    comprobante: Optional[str] = None


class ResumenIngresosOut(BaseModel):
    total_ingresado: float
    ingreso_promedio_diario: float
    ingreso_mes_actual: float


class IngresosPaginadosOut(BaseModel):
    items: List[IngresoOut]
    total: int
    pagina: int
    tamano: int
    total_paginas: int
    resumen: ResumenIngresosOut
    categorias_disponibles: List[str]
    metodos_disponibles: List[str]
