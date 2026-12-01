"""
CENTS - Utilidades de fechas, números, paginación y exportación CSV.

Compatible con los formatos de fecha del frontend ("01 Nov 2026", "01/11/2026",
"1-11-2026" y "2026-11-01").
"""

import csv
import io
import math
import re
from datetime import date
from typing import Any, Iterable, Optional, Sequence, Tuple

MESES = [
    "Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
    "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre",
]
MESES_ABREV = [
    "Ene", "Feb", "Mar", "Abr", "May", "Jun",
    "Jul", "Ago", "Sep", "Oct", "Nov", "Dic",
]

_MES_A_NUM = {}
for _i, _nombre in enumerate(MESES, start=1):
    _MES_A_NUM[_nombre.lower()] = _i
    _MES_A_NUM[_nombre[:3].lower()] = _i
_MES_A_NUM["sept"] = 9
_MES_A_NUM["set"] = 9
for _i, _ing in enumerate(
    ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"],
    start=1,
):
    _MES_A_NUM.setdefault(_ing, _i)


def parsear_fecha(texto: Any) -> Optional[date]:
    """Convierte '01 Nov 2026', '01/11/2026', '1-11-2026' o '2026-11-01' en date."""
    if isinstance(texto, date):
        return texto
    if not texto:
        return None
    t = str(texto).strip()
    try:
        m = re.match(r"^(\d{1,2})\s+([A-Za-zÁÉÍÓÚáéíóúñÑ]+)\.?\s+(\d{4})$", t)
        if m:
            mes = _MES_A_NUM.get(m.group(2).lower())
            return date(int(m.group(3)), mes, int(m.group(1))) if mes else None

        m = re.match(r"^(\d{1,2})[/\-.](\d{1,2})[/\-.](\d{4})$", t)
        if m:
            return date(int(m.group(3)), int(m.group(2)), int(m.group(1)))

        m = re.match(r"^(\d{4})-(\d{1,2})-(\d{1,2})$", t)
        if m:
            return date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    except ValueError:
        return None
    return None


def formatear_fecha(d: date) -> str:
    """date -> '01 Nov 2026'."""
    return f"{d.day:02d} {MESES_ABREV[d.month - 1]} {d.year}"


def normalizar_fecha(texto: Any) -> str:
    """Valida y normaliza una fecha al formato estándar '01 Nov 2026'."""
    d = parsear_fecha(texto)
    if d is None:
        raise ValueError("Fecha inválida. Usa formatos como 'dd/mm/aaaa', 'aaaa-mm-dd' o '01 Nov 2026'.")
    return formatear_fecha(d)


def fecha_orden(texto: Any) -> date:
    """Clave para ordenar fechas de más reciente a más antigua."""
    return parsear_fecha(texto) or date.min


def mes_de(texto: Any) -> Optional[Tuple[int, int]]:
    """'01 Nov 2026' -> (2026, 11); None si la fecha no es válida."""
    d = parsear_fecha(texto)
    return (d.year, d.month) if d else None


def parsear_filtro_mes(mes: Optional[str]) -> Optional[Tuple[int, int]]:
    """Acepta '2026-11' o '11/2026' y devuelve (2026, 11)."""
    if not mes:
        return None
    t = mes.strip()
    m = re.match(r"^(\d{4})-(\d{1,2})$", t)
    if m:
        anio, num_mes = int(m.group(1)), int(m.group(2))
        if 1 <= num_mes <= 12:
            return (anio, num_mes)
    m = re.match(r"^(\d{1,2})[/\-](\d{4})$", t)
    if m:
        num_mes, anio = int(m.group(1)), int(m.group(2))
        if 1 <= num_mes <= 12:
            return (anio, num_mes)
    raise ValueError("El parámetro 'mes' debe tener el formato 'AAAA-MM' (ej. '2026-11').")


def mes_actual() -> Tuple[int, int]:
    hoy = date.today()
    return (hoy.year, hoy.month)


def en_mes_actual(texto: Any) -> bool:
    return mes_de(texto) == mes_actual()


def nombre_mes(clave: Tuple[int, int]) -> str:
    return f"{MESES[clave[1] - 1]} {clave[0]}"


def a_numero(valor: Any) -> float:
    """Convierte '$1,250.50' / '12,5' / 15 a float."""
    if isinstance(valor, (int, float)):
        return float(valor)
    s = str(valor).replace("$", "").replace("%", "").replace(" ", "").strip()
    if not s:
        raise ValueError("Valor numérico vacío")
    if "," in s and "." in s:
        s = s.replace(",", "")
    elif "," in s:
        s = s.replace(",", ".")
    return float(s)


def paginar(items: Sequence[Any], pagina: int, tamano: int) -> dict:
    """Aplica paginación segura sobre una secuencia y devuelve metadatos."""
    total = len(items)
    total_paginas = max(1, math.ceil(total / tamano)) if tamano > 0 else 1
    pagina_segura = max(1, min(pagina, total_paginas))
    inicio = (pagina_segura - 1) * tamano
    visibles = list(items[inicio : inicio + tamano])
    return {
        "items": visibles,
        "total": total,
        "pagina": pagina_segura,
        "tamano": tamano,
        "total_paginas": total_paginas,
    }


def generar_csv(cabeceras: Sequence[str], filas: Iterable[Sequence[Any]]) -> str:
    """Genera un contenido CSV con BOM UTF-8 compatible con Excel."""
    buffer = io.StringIO()
    buffer.write("\ufeff")
    escritor = csv.writer(buffer)
    escritor.writerow(cabeceras)
    for fila in filas:
        escritor.writerow(fila)
    return buffer.getvalue()


def calcular_iniciales(primer_nombre: str, apellido: str = "") -> str:
    p = primer_nombre.strip()
    a = apellido.strip()
    iniciales = (p[0] if p else "") + (a[0] if a else "")
    return iniciales.upper() if iniciales else "U"
