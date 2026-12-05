"""Schemas para presupuestos y categorías."""

from typing import List, Optional
from pydantic import BaseModel, Field


class PresupuestoCreate(BaseModel):
    nombre: str = Field(..., min_length=1, max_length=120, examples=["Presupuesto de alimentación"])
    categoria: str = Field(..., min_length=1, max_length=60, examples=["Alimentación"])
    limite: float = Field(..., gt=0, examples=[250.00])
    periodo: str = Field(default="Mensual", max_length=40)
    mes_inicio: str = Field(default="Noviembre 2026", max_length=40)
    descripcion: Optional[str] = Field(default="", max_length=300)


class PresupuestoUpdate(BaseModel):
    nombre: Optional[str] = Field(default=None, min_length=1, max_length=120)
    categoria: Optional[str] = Field(default=None, min_length=1, max_length=60)
    limite: Optional[float] = Field(default=None, gt=0)
    periodo: Optional[str] = Field(default=None, max_length=40)
    mes_inicio: Optional[str] = Field(default=None, max_length=40)
    descripcion: Optional[str] = Field(default=None, max_length=300)


class AlertaPresupuestoOut(BaseModel):
    nivel: str
    categoria: str
    gastado: float
    limite: float
    porcentaje: int
    excedente: float
    restante: float
    titulo: str
    mensaje: str
    consejo: str


class PresupuestoOut(BaseModel):
    id: int
    categoria: str
    nombre: str = ""
    periodo: str = "Mensual"
    mes_inicio: str = "Noviembre 2026"
    descripcion: str = ""
    gastado: float
    limite: float
    porcentaje: int
    estado: str
    color: List[float]
    alerta_presupuesto: Optional[AlertaPresupuestoOut] = None


class ResumenPresupuestosOut(BaseModel):
    presupuesto_total: float
    total_gastado: float
    disponible: float
    porcentaje_utilizado: int
    presupuestos: List[PresupuestoOut]
    categorias: List[str]


class CategoriaCreate(BaseModel):
    nombre: str = Field(..., min_length=1, max_length=60, examples=["Mascotas"])
    limite: Optional[float] = Field(default=0.0, ge=0, examples=[120.00])


class CategoriasOut(BaseModel):
    categorias_gasto: List[str]
    categorias_ingreso: List[str]
    metodos_gasto: List[str]
    metodos_ingreso: List[str]
