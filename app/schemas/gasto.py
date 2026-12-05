"""Schemas para gastos."""

from typing import List, Optional
from pydantic import BaseModel, Field

from app.schemas.presupuesto import AlertaPresupuestoOut


class GastoBase(BaseModel):
    descripcion: str = Field(..., min_length=1, max_length=200, examples=["Supermercado semanal"])
    monto: float = Field(..., gt=0, examples=[86.50])
    categoria: str = Field(default="Alimentación", min_length=1, max_length=60)
    metodo: str = Field(default="Tarjeta", min_length=1, max_length=40)
    fecha: Optional[str] = Field(default=None, examples=["01/11/2026"])
    notas: Optional[str] = Field(default="", max_length=500)
    comprobante: Optional[str] = Field(default=None, max_length=255)


class GastoCreate(GastoBase):
    pass


class GastoUpdate(BaseModel):
    descripcion: Optional[str] = Field(default=None, min_length=1, max_length=200)
    monto: Optional[float] = Field(default=None, gt=0)
    categoria: Optional[str] = Field(default=None, min_length=1, max_length=60)
    metodo: Optional[str] = Field(default=None, min_length=1, max_length=40)
    fecha: Optional[str] = Field(default=None)
    notas: Optional[str] = Field(default=None, max_length=500)
    comprobante: Optional[str] = Field(default=None, max_length=255)


class GastoOut(BaseModel):
    id: int
    fecha: str
    descripcion: str
    categoria: str
    metodo: str
    monto: float
    notas: str = ""
    comprobante: Optional[str] = None
    alerta_presupuesto: Optional[AlertaPresupuestoOut] = None


class GastosPaginadosOut(BaseModel):
    items: List[GastoOut]
    total: int
    pagina: int
    tamano: int
    total_paginas: int
    total_monto_filtrado: float
    categorias_disponibles: List[str]
    metodos_disponibles: List[str]
