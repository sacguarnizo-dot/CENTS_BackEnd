"""Servicio del dashboard principal (KPIs, donut por categoría, historial 6 meses y últimos movimientos)."""

from collections import defaultdict
from typing import List

from app.core.utilidades import MESES_ABREV, fecha_orden, mes_de
from app.models.entidades import EspacioFinanciero


def obtener_dashboard(espacio: EspacioFinanciero) -> dict:
    gastos_ordenados = sorted(
        espacio.gastos,
        key=lambda r: (fecha_orden(r["fecha"]), r["id"]),
        reverse=True,
    )

    por_categoria = defaultdict(float)
    por_mes = defaultdict(float)
    for g in espacio.gastos:
        por_categoria[g["categoria"]] += g["monto"]
        clave = mes_de(g["fecha"])
        if clave:
            por_mes[clave] += g["monto"]

    total_real_gastos = sum(por_categoria.values())
    categorias_ordenadas = sorted(por_categoria.items(), key=lambda x: x[1], reverse=True)

    # Top 3 categorías + "Otros" para el gráfico de Donut (como en graficos.py)
    segmentos = []
    if total_real_gastos > 0:
        principales = categorias_ordenadas[:3]
        otros_monto = sum(m for _, m in categorias_ordenadas[3:])
        for cat, monto in principales:
            segmentos.append({
                "categoria": cat,
                "monto": round(monto, 2),
                "porcentaje": round((monto / total_real_gastos) * 100),
            })
        if otros_monto > 0:
            segmentos.append({
                "categoria": "Otros",
                "monto": round(otros_monto, 2),
                "porcentaje": round((otros_monto / total_real_gastos) * 100),
            })

    mayor_cat = categorias_ordenadas[0][0] if categorias_ordenadas else "Sin gastos"
    mayor_pct = round((categorias_ordenadas[0][1] / total_real_gastos) * 100) if total_real_gastos > 0 else 0

    # Historial de los últimos 6 meses disponibles (o ventana Jun-Nov si hay datos)
    meses_ordenados = sorted(por_mes.keys())[-6:]
    historial: List[dict] = [
        {
            "mes": MESES_ABREV[m - 1],
            "anio": a,
            "numero_mes": m,
            "total": round(por_mes[(a, m)], 2),
        }
        for (a, m) in meses_ordenados
    ]

    variacion = 0.0
    if len(meses_ordenados) >= 2:
        prev = por_mes[meses_ordenados[-2]]
        curr = por_mes[meses_ordenados[-1]]
        if prev > 0:
            variacion = round(((curr - prev) / prev) * 100, 1)

    return {
        "total_gastado": round(espacio.total_gastado, 2),
        "presupuesto_total": round(espacio.presupuesto_total, 2),
        "presupuesto_restante": round(espacio.presupuesto_total - espacio.total_gastado, 2),
        "gasto_promedio_diario": round(espacio.gasto_promedio_diario, 2),
        "mayor_categoria": mayor_cat,
        "mayor_categoria_porcentaje": mayor_pct,
        "variacion_mes_anterior_pct": variacion,
        "gastos_por_categoria": segmentos,
        "historial_mensual": historial,
        "ultimos_movimientos": gastos_ordenados[:5],
    }


def obtener_consejos() -> dict:
    return {
        "consejo_del_dia": {
            "titulo": "CONSEJO DEL DÍA",
            "descripcion": "Revisa tus gastos cada semana para mantener tu presupuesto. Pequeñas revisiones periódicas evitan sorpresas a fin de mes.",
            "icono": "lightbulb-on-outline",
        },
        "recomendaciones": [
            {
                "titulo": "Automatiza tu ahorro",
                "descripcion": "Aparta un monto fijo apenas recibas tus ingresos.",
                "icono": "piggy-bank-outline",
            },
            {
                "titulo": "Controla los gastos hormiga",
                "descripcion": "Identifica pequeños consumos diarios que suman al final del mes.",
                "icono": "magnify",
            },
            {
                "titulo": "Crea un fondo de emergencia",
                "descripcion": "Procura destinar un pequeño porcentaje para imprevistos.",
                "icono": "shield-check-outline",
            },
        ],
    }
