"""Schemas para inversiones de Renta Fija y Renta Variable."""

from typing import List, Optional
from pydantic import BaseModel, Field


class InversionFijaCreate(BaseModel):
    descripcion: str = Field(..., min_length=1, max_length=160, examples=["Poliza de Acumulación"])
    entidad: str = Field(..., min_length=1, max_length=120, examples=["PRODUBANCO"])
    tasa: str = Field(..., min_length=1, max_length=20, examples=["7%"])
    dias: int = Field(..., ge=1, examples=[365])
    monto: float = Field(..., gt=0, examples=[2000.00])
    fecha: Optional[str] = Field(default=None, examples=["01/11/2026"])


class InversionFijaUpdate(BaseModel):
    descripcion: Optional[str] = Field(default=None, min_length=1, max_length=160)
    entidad: Optional[str] = Field(default=None, min_length=1, max_length=120)
    tasa: Optional[str] = Field(default=None, min_length=1, max_length=20)
    dias: Optional[int] = Field(default=None, ge=1)
    monto: Optional[float] = Field(default=None, gt=0)
    fecha: Optional[str] = Field(default=None)


class InversionFijaOut(BaseModel):
    id: int
    fecha: str
    descripcion: str
    entidad: str
    tasa: str
    dias: str
    monto: float


class InversionVariableCreate(BaseModel):
    accion: str = Field(..., min_length=1, max_length=160, examples=["APPLE"])
    broker: str = Field(..., min_length=1, max_length=100, examples=["XTB"])
    costo: float = Field(..., gt=0, examples=[189.40])
    cantidad: int = Field(..., ge=1, examples=[2])
    monto: Optional[float] = Field(default=None, gt=0)
    comision: float = Field(default=0.0, ge=0)
    costo_total: Optional[float] = Field(default=None, ge=0)
    fecha: Optional[str] = Field(default=None, examples=["01/11/2026"])


class InversionVariableUpdate(BaseModel):
    accion: Optional[str] = Field(default=None, min_length=1, max_length=160)
    broker: Optional[str] = Field(default=None, min_length=1, max_length=100)
    costo: Optional[float] = Field(default=None, gt=0)
    cantidad: Optional[int] = Field(default=None, ge=1)
    monto: Optional[float] = Field(default=None, gt=0)
    comision: Optional[float] = Field(default=None, ge=0)
    costo_total: Optional[float] = Field(default=None, ge=0)
    fecha: Optional[str] = Field(default=None)


class InversionVariableOut(BaseModel):
    id: int
    fecha: str
    accion: str
    broker: str
    costo: float
    cantidad: int
    monto: float
    comision: float
    costo_total: float


class TablaInversionFijaPaginada(BaseModel):
    items: List[InversionFijaOut]
    total: int
    pagina: int
    tamano: int
    total_paginas: int


class TablaInversionVariablePaginada(BaseModel):
    items: List[InversionVariableOut]
    total: int
    pagina: int
    tamano: int
    total_paginas: int


class InversionesDashboardOut(BaseModel):
    renta_fija: TablaInversionFijaPaginada
    renta_variable: TablaInversionVariablePaginada
    entidades_disponibles: List[str]
    total_invertido_fija: float
    total_invertido_variable: float
