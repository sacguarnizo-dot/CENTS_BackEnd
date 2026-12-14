"""
CENTS - Entidades del esquema SQLite (`schema.sql`) y mappers hacia el contrato JSON del frontend.
"""

from dataclasses import dataclass
from typing import Any, Dict, List, Optional

from app.core.utilidades import formatear_fecha, parsear_fecha

CATEGORIAS_GASTO_DEFECTO: List[str] = [
    "Alimentación",
    "Transporte",
    "Vivienda",
    "Salud",
    "Ocio",
    "Servicios",
    "Entretenimiento",
]

CATEGORIAS_INGRESO_DEFECTO: List[str] = [
    "Salario",
    "Freelance",
    "Intereses",
    "Bonos",
]

COLORES_CATEGORIA_DEFECTO: Dict[str, str] = {
    "Alimentación": "#10B981",
    "Transporte": "#3B82F6",
    "Vivienda": "#F59E0B",
    "Salud": "#EF4444",
    "Ocio": "#8B5CF6",
    "Servicios": "#06B6D4",
    "Entretenimiento": "#EC4899",
    "Salario": "#10B981",
    "Freelance": "#3B82F6",
    "Intereses": "#06B6D4",
    "Bonos": "#F59E0B",
}

PERIODOS_VALIDOS = ("SEMANAL", "QUINCENAL", "MENSUAL", "ANUAL")
ESTADOS_RV_VALIDOS = ("ACTIVA", "CERRADA", "CANCELADA")
ESTADOS_RF_VALIDOS = ("ACTIVA", "VENCIDA", "CANCELADA")
TEMAS_SQL_VALIDOS = ("light", "dark", "system")

_MONEDA_A_UI = {
    "USD": "USD ($)",
    "EUR": "EUR (€)",
    "MXN": "MXN (Peso)",
}
_IDIOMA_A_UI = {
    "es": "Español (ES)",
    "en": "English (EN)",
    "pt": "Português (PT)",
}
_UI_A_IDIOMA = {
    "Español (ES)": "es",
    "English (EN)": "en",
    "Português (PT)": "pt",
    "es": "es",
    "en": "en",
    "pt": "pt",
}
_TEMA_A_UI = {
    "light": "claro",
    "dark": "oscuro",
    "system": "sistema",
}
_UI_A_TEMA = {
    "claro": "light",
    "light": "light",
    "oscuro": "dark",
    "dark": "dark",
    "sistema": "system",
    "system": "system",
}

MESES_LARGO = [
    "enero", "febrero", "marzo", "abril", "mayo", "junio",
    "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre",
]


def normalizar_moneda_sql(valor: Optional[str]) -> str:
    if not valor:
        return "USD"
    codigo = str(valor).strip().split(" ")[0].upper()
    return codigo if codigo in _MONEDA_A_UI else "USD"


def normalizar_idioma_sql(valor: Optional[str]) -> str:
    if not valor:
        return "es"
    return _UI_A_IDIOMA.get(str(valor).strip(), "es")


def normalizar_tema_sql(valor: Optional[str]) -> str:
    if not valor:
        return "light"
    return _UI_A_TEMA.get(str(valor).strip().lower(), "light")


def iniciales_de(nombre_completo: str) -> str:
    partes = [p for p in (nombre_completo or "").strip().split() if p]
    if not partes:
        return "U"
    if len(partes) == 1:
        return partes[0][:2].upper()
    return (partes[0][0] + partes[1][0]).upper()


def fecha_registro_ui(fecha_iso: str) -> str:
    solo_fecha = str(fecha_iso or "").split(" ")[0].split("T")[0]
    d = parsear_fecha(solo_fecha)
    if d is None:
        return str(fecha_iso or "")
    return f"{d.day} de {MESES_LARGO[d.month - 1]} de {d.year}"


def fecha_sql_a_ui(fecha_sql: str) -> str:
    d = parsear_fecha(fecha_sql)
    return formatear_fecha(d) if d else str(fecha_sql or "")


def fecha_ui_a_sql(fecha_txt: Any) -> str:
    d = parsear_fecha(fecha_txt)
    if d is None:
        raise ValueError("La fecha no es válida. Usa dd/mm/aaaa, aaaa-mm-dd o '01 Nov 2026'.")
    return d.isoformat()


def parsear_tasa(valor: Any) -> float:
    if isinstance(valor, (int, float)):
        return float(valor)
    limpio = str(valor or "0").replace("%", "").replace(",", ".").strip()
    return float(limpio)


def formatear_tasa_ui(tasa: float) -> str:
    texto = f"{float(tasa):g}"
    if "." in texto:
        texto = texto.replace(".", ",")
    return f"{texto}%"


def evaluar_estado_presupuesto(gastado: float, limite: float) -> Dict[str, Any]:
    pct = int((gastado / limite) * 100) if limite > 0 else 0
    if pct > 100:
        estado, color = "¡Presupuesto excedido!", [0.937, 0.267, 0.267, 1]
    elif pct >= 85:
        estado, color = "Cerca del límite", [0.96, 0.62, 0.04, 1]
    else:
        estado, color = "Dentro del presupuesto", [0.086, 0.686, 0.38, 1]
    return {"porcentaje": pct, "estado": estado, "color": color}


@dataclass
class Cuenta:
    id_usuario: int
    nombre_completo: str
    correo_electronico: str
    contrasena: str
    fecha_registro: str


@dataclass
class Perfil:
    id_perfil: int
    id_usuario: int
    telefono: str = "+593 99 000 0000"
    foto: str = ""
    moneda_principal: str = "USD"
    idioma: str = "es"
    tema_apariencia: str = "light"


@dataclass
class CategoriaIngreso:
    id_cat_ing: int
    id_usuario: int
    nombre: str
    color: str = "#10B981"


@dataclass
class CategoriaGasto:
    id_cat_gas: int
    id_usuario: int
    nombre: str
    color: str = "#3B82F6"


@dataclass
class TransaccionIngreso:
    id_trans_ing: int
    id_usuario: int
    id_cat_ing: int
    metodo_pago: str
    monto: float
    descripcion: str
    fecha: str
    nota: str = ""
    comprobante: str = ""


@dataclass
class TransaccionGasto:
    id_trans_gas: int
    id_usuario: int
    id_cat_gas: int
    metodo_pago: str
    monto: float
    descripcion: str
    fecha: str
    nota: str = ""
    comprobante: str = ""


@dataclass
class Presupuesto:
    id_presupuesto: int
    id_usuario: int
    id_cat_gas: int
    nombre: str
    monto_limite: float
    periodo: str = "MENSUAL"
    mes_inicio: str = "2026-11-01"
    descripcion: str = ""


@dataclass
class InversionRentaFija:
    id_inversion_rf: int
    id_usuario: int
    fecha_inicio: str
    instrumento: str
    entidad: str
    plazo_dias: int
    tasa_interes: float
    capital_invertido: float
    comision: float = 0.0
    costo_operacion: float = 0.0
    estado: str = "ACTIVA"


@dataclass
class InversionRentaVariable:
    id_inversion_rv: int
    id_usuario: int
    fecha_operacion: str
    accion: str
    ticker: str
    broker_entidad: str
    cantidad: float
    precio_unitario: float
    comision: float = 0.0
    costo_total: float = 0.0
    estado: str = "ACTIVA"


@dataclass
class ConsejoFinanciero:
    id_consejo: int
    id_cat_gas: Optional[int]
    titulo: str
    contenido: str
    activo: int = 1


def usuario_a_frontend(cuenta: Cuenta, perfil: Perfil) -> Dict[str, Any]:
    partes = cuenta.nombre_completo.strip().split(" ", 1)
    primer_nombre = partes[0] if partes else cuenta.nombre_completo
    apellido = partes[1] if len(partes) > 1 else ""
    anio = str(cuenta.fecha_registro or "2026")[:4] or "2026"
    return {
        "id": f"FIN {anio} {cuenta.id_usuario:05d}",
        "id_usuario": cuenta.id_usuario,
        "nombre": cuenta.nombre_completo,
        "primer_nombre": primer_nombre,
        "apellido": apellido,
        "correo": cuenta.correo_electronico,
        "telefono": perfil.telefono or "",
        "tipo_cuenta": "Personal",
        "fecha_registro": fecha_registro_ui(cuenta.fecha_registro),
        "moneda": _MONEDA_A_UI.get(perfil.moneda_principal, "USD ($)"),
        "idioma": _IDIOMA_A_UI.get(perfil.idioma, "Español (ES)"),
        "tema": _TEMA_A_UI.get(perfil.tema_apariencia, "claro"),
        "iniciales": iniciales_de(cuenta.nombre_completo),
        "foto": perfil.foto or "",
    }


def gasto_a_frontend(reg: TransaccionGasto, categoria: str) -> Dict[str, Any]:
    return {
        "id": reg.id_trans_gas,
        "fecha": fecha_sql_a_ui(reg.fecha),
        "descripcion": reg.descripcion or "",
        "categoria": categoria,
        "metodo": reg.metodo_pago or "Tarjeta",
        "monto": round(float(reg.monto), 2),
        "notas": reg.nota or "",
        "comprobante": reg.comprobante or "",
    }


def ingreso_a_frontend(reg: TransaccionIngreso, categoria: str) -> Dict[str, Any]:
    return {
        "id": reg.id_trans_ing,
        "fecha": fecha_sql_a_ui(reg.fecha),
        "descripcion": reg.descripcion or "",
        "categoria": categoria,
        "metodo": reg.metodo_pago or "Transferencia",
        "monto": round(float(reg.monto), 2),
        "notas": reg.nota or "",
        "comprobante": reg.comprobante or "",
    }


def presupuesto_a_frontend(reg: Presupuesto, categoria: str, gastado: float) -> Dict[str, Any]:
    evaluacion = evaluar_estado_presupuesto(gastado, reg.monto_limite)
    return {
        "id": reg.id_presupuesto,
        "categoria": categoria,
        "nombre": reg.nombre,
        "limite": round(float(reg.monto_limite), 2),
        "periodo": reg.periodo,
        "mes_inicio": reg.mes_inicio,
        "descripcion": reg.descripcion or "",
        "gastado": round(float(gastado), 2),
        "porcentaje": evaluacion["porcentaje"],
        "estado": evaluacion["estado"],
        "color": evaluacion["color"],
    }


def inversion_fija_a_frontend(reg: InversionRentaFija) -> Dict[str, Any]:
    return {
        "id": reg.id_inversion_rf,
        "fecha": fecha_sql_a_ui(reg.fecha_inicio),
        "descripcion": reg.instrumento,
        "entidad": reg.entidad,
        "tasa": formatear_tasa_ui(reg.tasa_interes),
        "dias": str(reg.plazo_dias),
        "monto": round(float(reg.capital_invertido), 2),
        "comision": round(float(reg.comision), 2),
        "costo_operacion": round(float(reg.costo_operacion), 2),
        "estado": reg.estado,
    }


def inversion_variable_a_frontend(reg: InversionRentaVariable) -> Dict[str, Any]:
    cant = int(reg.cantidad) if float(reg.cantidad).is_integer() else float(reg.cantidad)
    return {
        "id": reg.id_inversion_rv,
        "fecha": fecha_sql_a_ui(reg.fecha_operacion),
        "accion": reg.accion,
        "ticker": reg.ticker,
        "broker": reg.broker_entidad or "",
        "costo": round(float(reg.precio_unitario), 2),
        "cantidad": cant,
        "monto": round(float(reg.cantidad) * float(reg.precio_unitario), 2),
        "comision": round(float(reg.comision), 2),
        "costo_total": round(float(reg.costo_total), 2),
        "estado": reg.estado,
    }
