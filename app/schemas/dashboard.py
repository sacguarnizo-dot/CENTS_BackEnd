"""Schemas para el dashboard principal (VistaInicio)."""

from typing import List
from pydantic import BaseModel

from app.schemas.gasto import GastoOut


class SegmentoDonutOut(BaseModel):
    categoria: str
    monto: float
    porcentaje: int


class MesHistorialOut(BaseModel):
    mes: str
    anio: int
    numero_mes: int
    total: float


class DashboardOut(BaseModel):
    total_gastado: float
    presupuesto_total: float
    presupuesto_restante: float
    gasto_promedio_diario: float
    mayor_categoria: str
    mayor_categoria_porcentaje: int
    variacion_mes_anterior_pct: float
    gastos_por_categoria: List[SegmentoDonutOut]
    historial_mensual: List[MesHistorialOut]
    ultimos_movimientos: List[GastoOut]
