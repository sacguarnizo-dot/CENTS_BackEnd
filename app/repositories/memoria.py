"""
CENTS - Almacén en memoria inicializado con los datos del frontend.

Reemplazable en el futuro por repositorios conectados a base de datos sin
modificar routers ni contratos de API.
"""

from copy import deepcopy
from datetime import date
from typing import Dict, Optional, Set

from app.core.seguridad import hashear_contrasena
from app.core.utilidades import calcular_iniciales, formatear_fecha
from app.models.entidades import (
    CATEGORIAS_GASTO_DEFECTO,
    DatosUsuario,
    EspacioFinanciero,
)


def _gastos_semilla():
    return [
        {"id": 1, "fecha": "01 Nov 2026", "descripcion": "Supermercado semanal", "categoria": "Alimentación", "metodo": "Tarjeta", "monto": 86.50, "notas": "", "comprobante": None},
        {"id": 2, "fecha": "31 Oct 2026", "descripcion": "Taxi al trabajo", "categoria": "Transporte", "metodo": "Efectivo", "monto": 12.00, "notas": "", "comprobante": None},
        {"id": 3, "fecha": "30 Oct 2026", "descripcion": "Internet hogar", "categoria": "Servicios", "metodo": "Transferencia", "monto": 35.00, "notas": "", "comprobante": None},
        {"id": 4, "fecha": "29 Oct 2026", "descripcion": "Cena con amigos", "categoria": "Entretenimiento", "metodo": "Tarjeta", "monto": 28.50, "notas": "", "comprobante": None},
        {"id": 5, "fecha": "28 Oct 2026", "descripcion": "Compra farmacia", "categoria": "Salud", "metodo": "Efectivo", "monto": 16.80, "notas": "", "comprobante": None},
        {"id": 6, "fecha": "27 Oct 2026", "descripcion": "Pago de arriendo", "categoria": "Vivienda", "metodo": "Transferencia", "monto": 350.00, "notas": "", "comprobante": None},
        {"id": 7, "fecha": "26 Oct 2026", "descripcion": "Combustible", "categoria": "Transporte", "metodo": "Tarjeta", "monto": 40.00, "notas": "", "comprobante": None},
        {"id": 8, "fecha": "25 Oct 2026", "descripcion": "Café y desayuno", "categoria": "Alimentación", "metodo": "Efectivo", "monto": 8.75, "notas": "", "comprobante": None},
        {"id": 9, "fecha": "24 Oct 2026", "descripcion": "Suscripción música", "categoria": "Entretenimiento", "metodo": "Tarjeta", "monto": 5.99, "notas": "", "comprobante": None},
        {"id": 10, "fecha": "23 Oct 2026", "descripcion": "Productos de limpieza", "categoria": "Vivienda", "metodo": "Tarjeta", "monto": 22.40, "notas": "", "comprobante": None},
        {"id": 11, "fecha": "22 Oct 2026", "descripcion": "Pago de luz", "categoria": "Servicios", "metodo": "Transferencia", "monto": 28.40, "notas": "", "comprobante": None},
        {"id": 12, "fecha": "20 Oct 2026", "descripcion": "Mercado de frutas", "categoria": "Alimentación", "metodo": "Efectivo", "monto": 18.60, "notas": "", "comprobante": None},
        {"id": 13, "fecha": "18 Oct 2026", "descripcion": "Cine y palomitas", "categoria": "Entretenimiento", "metodo": "Tarjeta", "monto": 14.50, "notas": "", "comprobante": None},
        {"id": 14, "fecha": "15 Oct 2026", "descripcion": "Pasaje de bus", "categoria": "Transporte", "metodo": "Efectivo", "monto": 6.00, "notas": "", "comprobante": None},
        {"id": 15, "fecha": "12 Oct 2026", "descripcion": "Consulta médica", "categoria": "Salud", "metodo": "Tarjeta", "monto": 45.00, "notas": "", "comprobante": None},
        {"id": 16, "fecha": "08 Oct 2026", "descripcion": "Plan de celular", "categoria": "Servicios", "metodo": "Transferencia", "monto": 22.00, "notas": "", "comprobante": None},
        {"id": 17, "fecha": "28 Sep 2026", "descripcion": "Pago de arriendo", "categoria": "Vivienda", "metodo": "Transferencia", "monto": 350.00, "notas": "", "comprobante": None},
        {"id": 18, "fecha": "22 Sep 2026", "descripcion": "Supermercado quincenal", "categoria": "Alimentación", "metodo": "Tarjeta", "monto": 74.30, "notas": "", "comprobante": None},
        {"id": 19, "fecha": "17 Sep 2026", "descripcion": "Gasolina", "categoria": "Transporte", "metodo": "Tarjeta", "monto": 38.00, "notas": "", "comprobante": None},
        {"id": 20, "fecha": "10 Sep 2026", "descripcion": "Salida a restaurante", "categoria": "Ocio", "metodo": "Tarjeta", "monto": 32.50, "notas": "", "comprobante": None},
        {"id": 21, "fecha": "05 Sep 2026", "descripcion": "Internet hogar", "categoria": "Servicios", "metodo": "Transferencia", "monto": 35.00, "notas": "", "comprobante": None},
        {"id": 22, "fecha": "29 Ago 2026", "descripcion": "Pago de arriendo", "categoria": "Vivienda", "metodo": "Transferencia", "monto": 350.00, "notas": "", "comprobante": None},
        {"id": 23, "fecha": "21 Ago 2026", "descripcion": "Compra de ropa", "categoria": "Ocio", "metodo": "Tarjeta", "monto": 59.90, "notas": "", "comprobante": None},
        {"id": 24, "fecha": "09 Ago 2026", "descripcion": "Medicinas", "categoria": "Salud", "metodo": "Efectivo", "monto": 19.75, "notas": "", "comprobante": None},
    ]


def _ingresos_semilla():
    return [
        {"id": 1, "fecha": "01 Nov 2026", "descripcion": "Freelance salario", "categoria": "Salario", "metodo": "Transferencia", "monto": 1005.00, "notas": "", "comprobante": None},
        {"id": 2, "fecha": "31 Oct 2026", "descripcion": "Trabajo de diseño web", "categoria": "Freelance", "metodo": "Depósito", "monto": 42.00, "notas": "", "comprobante": None},
        {"id": 3, "fecha": "30 Oct 2026", "descripcion": "Dinero de ahorros", "categoria": "Intereses", "metodo": "Efectivo", "monto": 33.00, "notas": "", "comprobante": None},
        {"id": 4, "fecha": "27 Oct 2026", "descripcion": "Regalo de cumpleaños", "categoria": "Bonos", "metodo": "Efectivo", "monto": 28.00, "notas": "", "comprobante": None},
        {"id": 5, "fecha": "26 Oct 2026", "descripcion": "Pago por asesoria", "categoria": "Salario", "metodo": "Transferencia", "monto": 30.00, "notas": "", "comprobante": None},
        {"id": 6, "fecha": "25 Oct 2026", "descripcion": "Trabajo de la semana", "categoria": "Salario", "metodo": "Transferencia", "monto": 250.00, "notas": "", "comprobante": None},
        {"id": 7, "fecha": "24 Oct 2026", "descripcion": "Cobro de una deuda", "categoria": "Intereses", "metodo": "Efectivo", "monto": 27.00, "notas": "", "comprobante": None},
        {"id": 8, "fecha": "22 Oct 2026", "descripcion": "Proyecto de logotipo", "categoria": "Freelance", "metodo": "Transferencia", "monto": 180.00, "notas": "", "comprobante": None},
        {"id": 9, "fecha": "20 Oct 2026", "descripcion": "Intereses de ahorro", "categoria": "Intereses", "metodo": "Depósito", "monto": 12.40, "notas": "", "comprobante": None},
        {"id": 10, "fecha": "18 Oct 2026", "descripcion": "Bono por desempeño", "categoria": "Bonos", "metodo": "Transferencia", "monto": 150.00, "notas": "", "comprobante": None},
        {"id": 11, "fecha": "15 Oct 2026", "descripcion": "Salario quincenal", "categoria": "Salario", "metodo": "Transferencia", "monto": 520.00, "notas": "", "comprobante": None},
        {"id": 12, "fecha": "12 Oct 2026", "descripcion": "Clases particulares", "categoria": "Freelance", "metodo": "Efectivo", "monto": 60.00, "notas": "", "comprobante": None},
        {"id": 13, "fecha": "09 Oct 2026", "descripcion": "Reembolso de gastos", "categoria": "Bonos", "metodo": "Depósito", "monto": 35.00, "notas": "", "comprobante": None},
        {"id": 14, "fecha": "03 Oct 2026", "descripcion": "Salario quincenal", "categoria": "Salario", "metodo": "Transferencia", "monto": 520.00, "notas": "", "comprobante": None},
        {"id": 15, "fecha": "30 Sep 2026", "descripcion": "Rendimiento de póliza", "categoria": "Intereses", "metodo": "Depósito", "monto": 58.30, "notas": "", "comprobante": None},
        {"id": 16, "fecha": "25 Sep 2026", "descripcion": "Diseño de página web", "categoria": "Freelance", "metodo": "Transferencia", "monto": 240.00, "notas": "", "comprobante": None},
        {"id": 17, "fecha": "20 Sep 2026", "descripcion": "Salario quincenal", "categoria": "Salario", "metodo": "Transferencia", "monto": 520.00, "notas": "", "comprobante": None},
        {"id": 18, "fecha": "14 Sep 2026", "descripcion": "Venta de equipo usado", "categoria": "Bonos", "metodo": "Efectivo", "monto": 95.00, "notas": "", "comprobante": None},
        {"id": 19, "fecha": "06 Sep 2026", "descripcion": "Salario quincenal", "categoria": "Salario", "metodo": "Transferencia", "monto": 520.00, "notas": "", "comprobante": None},
        {"id": 20, "fecha": "28 Ago 2026", "descripcion": "Asesoría contable", "categoria": "Freelance", "metodo": "Depósito", "monto": 130.00, "notas": "", "comprobante": None},
        {"id": 21, "fecha": "20 Ago 2026", "descripcion": "Salario quincenal", "categoria": "Salario", "metodo": "Transferencia", "monto": 520.00, "notas": "", "comprobante": None},
        {"id": 22, "fecha": "15 Ago 2026", "descripcion": "Intereses de cuenta", "categoria": "Intereses", "metodo": "Depósito", "monto": 9.85, "notas": "", "comprobante": None},
        {"id": 23, "fecha": "08 Ago 2026", "descripcion": "Bono de verano", "categoria": "Bonos", "metodo": "Transferencia", "monto": 200.00, "notas": "", "comprobante": None},
        {"id": 24, "fecha": "02 Ago 2026", "descripcion": "Salario quincenal", "categoria": "Salario", "metodo": "Transferencia", "monto": 520.00, "notas": "", "comprobante": None},
    ]


def _presupuestos_semilla():
    return [
        {"id": 1, "categoria": "Alimentación", "nombre": "Presupuesto Alimentación", "periodo": "Mensual", "mes_inicio": "Noviembre 2026", "descripcion": "", "gastado": 180.00, "limite": 250.00, "porcentaje": 72, "estado": "Dentro del presupuesto", "color": [0.086, 0.686, 0.38, 1]},
        {"id": 2, "categoria": "Transporte", "nombre": "Presupuesto Transporte", "periodo": "Mensual", "mes_inicio": "Noviembre 2026", "descripcion": "", "gastado": 90.00, "limite": 120.00, "porcentaje": 75, "estado": "Dentro del presupuesto", "color": [0.086, 0.686, 0.38, 1]},
        {"id": 3, "categoria": "Vivienda", "nombre": "Presupuesto Vivienda", "periodo": "Mensual", "mes_inicio": "Noviembre 2026", "descripcion": "", "gastado": 450.00, "limite": 500.00, "porcentaje": 90, "estado": "Cerca del límite", "color": [0.96, 0.62, 0.04, 1]},
        {"id": 4, "categoria": "Salud", "nombre": "Presupuesto Salud", "periodo": "Mensual", "mes_inicio": "Noviembre 2026", "descripcion": "", "gastado": 65.00, "limite": 100.00, "porcentaje": 65, "estado": "Dentro del presupuesto", "color": [0.086, 0.686, 0.38, 1]},
        {"id": 5, "categoria": "Entretenimiento", "nombre": "Presupuesto Entretenimiento", "periodo": "Mensual", "mes_inicio": "Noviembre 2026", "descripcion": "", "gastado": 115.00, "limite": 100.00, "porcentaje": 115, "estado": "¡Presupuesto excedido!", "color": [0.937, 0.267, 0.267, 1]},
        {"id": 6, "categoria": "Servicios", "nombre": "Presupuesto Servicios", "periodo": "Mensual", "mes_inicio": "Noviembre 2026", "descripcion": "", "gastado": 145.00, "limite": 200.00, "porcentaje": 73, "estado": "Dentro del presupuesto", "color": [0.086, 0.686, 0.38, 1]},
    ]


def _inversiones_fija_semilla():
    return [
        {"id": 1, "fecha": "01 Nov 2026", "descripcion": "Poliza de Acumulación", "entidad": "PRODUBANCO", "tasa": "7%", "dias": "365", "monto": 2000.00},
        {"id": 2, "fecha": "31 Oct 2026", "descripcion": "Poliza de Acumulación", "entidad": "BANCO GUAYAQUIL", "tasa": "7%", "dias": "365", "monto": 500.00},
        {"id": 3, "fecha": "30 Oct 2026", "descripcion": "Certificado de Tesoreria", "entidad": "BCE", "tasa": "2,56%", "dias": "90", "monto": 2500.00},
        {"id": 4, "fecha": "29 Oct 2026", "descripcion": "Bonos del Estado", "entidad": "Ministerio de Finanzas", "tasa": "11,11%", "dias": "1460", "monto": 1000.00},
        {"id": 5, "fecha": "28 Oct 2026", "descripcion": "Certificado de Tesoreria", "entidad": "BCE", "tasa": "2,56%", "dias": "90", "monto": 2500.00},
        {"id": 6, "fecha": "20 Oct 2026", "descripcion": "Poliza de Acumulación", "entidad": "BANCO PICHINCHA", "tasa": "6,5%", "dias": "180", "monto": 1500.00},
        {"id": 7, "fecha": "14 Oct 2026", "descripcion": "Certificado de Tesoreria", "entidad": "BCE", "tasa": "2,56%", "dias": "90", "monto": 3000.00},
        {"id": 8, "fecha": "07 Oct 2026", "descripcion": "Bonos del Estado", "entidad": "Ministerio de Finanzas", "tasa": "11,11%", "dias": "1460", "monto": 800.00},
        {"id": 9, "fecha": "29 Sep 2026", "descripcion": "Poliza de Acumulación", "entidad": "PRODUBANCO", "tasa": "7%", "dias": "365", "monto": 1200.00},
        {"id": 10, "fecha": "21 Sep 2026", "descripcion": "Certificado de Depósito", "entidad": "BANCO GUAYAQUIL", "tasa": "5,75%", "dias": "120", "monto": 700.00},
        {"id": 11, "fecha": "12 Sep 2026", "descripcion": "Poliza de Acumulación", "entidad": "BANCO PICHINCHA", "tasa": "6,5%", "dias": "180", "monto": 950.00},
        {"id": 12, "fecha": "30 Ago 2026", "descripcion": "Certificado de Tesoreria", "entidad": "BCE", "tasa": "2,56%", "dias": "90", "monto": 2200.00},
        {"id": 13, "fecha": "22 Ago 2026", "descripcion": "Bonos del Estado", "entidad": "Ministerio de Finanzas", "tasa": "11,11%", "dias": "1460", "monto": 600.00},
        {"id": 14, "fecha": "11 Ago 2026", "descripcion": "Poliza de Acumulación", "entidad": "PRODUBANCO", "tasa": "7%", "dias": "365", "monto": 1800.00},
        {"id": 15, "fecha": "03 Ago 2026", "descripcion": "Certificado de Depósito", "entidad": "BANCO GUAYAQUIL", "tasa": "5,75%", "dias": "120", "monto": 400.00},
    ]


def _inversiones_variable_semilla():
    return [
        {"id": 1, "fecha": "01 Nov 2026", "accion": "FONDO DE INVERSIÓN COTIZADO ETF", "broker": "MERCAPITAL", "costo": 1.06, "cantidad": 300, "monto": 318.00, "comision": 70.00, "costo_total": 340.00},
        {"id": 2, "fecha": "31 Oct 2026", "accion": "VERIZON", "broker": "XTB", "costo": 45.24, "cantidad": 3, "monto": 135.72, "comision": 70.00, "costo_total": 226.00},
        {"id": 3, "fecha": "30 Oct 2026", "accion": "CORPORACION FAVORITA C.A", "broker": "MERCAPITAL", "costo": 2.07, "cantidad": 100, "monto": 270.00, "comision": 0.00, "costo_total": 81.90},
        {"id": 4, "fecha": "29 Oct 2026", "accion": "BANCO DEL AUSTRO", "broker": "MERCAPITAL", "costo": 0.52, "cantidad": 300, "monto": 156.00, "comision": 70.00, "costo_total": 388.00},
        {"id": 5, "fecha": "28 Oct 2026", "accion": "BlackBerry", "broker": "XTB", "costo": 8.19, "cantidad": 10, "monto": 81.90, "comision": 0.00, "costo_total": 135.72},
        {"id": 6, "fecha": "21 Oct 2026", "accion": "TESLA", "broker": "XTB", "costo": 215.30, "cantidad": 2, "monto": 430.60, "comision": 3.50, "costo_total": 434.10},
        {"id": 7, "fecha": "15 Oct 2026", "accion": "BANCO PICHINCHA", "broker": "MERCAPITAL", "costo": 0.31, "cantidad": 500, "monto": 155.00, "comision": 10.00, "costo_total": 165.00},
        {"id": 8, "fecha": "08 Oct 2026", "accion": "APPLE", "broker": "XTB", "costo": 189.40, "cantidad": 2, "monto": 378.80, "comision": 3.50, "costo_total": 382.30},
        {"id": 9, "fecha": "30 Sep 2026", "accion": "CORPORACION FAVORITA C.A", "broker": "MERCAPITAL", "costo": 2.07, "cantidad": 150, "monto": 310.50, "comision": 12.00, "costo_total": 322.50},
        {"id": 10, "fecha": "23 Sep 2026", "accion": "ETF S&P 500", "broker": "XTB", "costo": 512.10, "cantidad": 1, "monto": 512.10, "comision": 0.00, "costo_total": 512.10},
        {"id": 11, "fecha": "16 Sep 2026", "accion": "MICROSOFT", "broker": "XTB", "costo": 402.75, "cantidad": 1, "monto": 402.75, "comision": 3.50, "costo_total": 406.25},
        {"id": 12, "fecha": "09 Sep 2026", "accion": "BANCO DEL AUSTRO", "broker": "MERCAPITAL", "costo": 0.52, "cantidad": 400, "monto": 208.00, "comision": 10.00, "costo_total": 218.00},
        {"id": 13, "fecha": "26 Ago 2026", "accion": "NVIDIA", "broker": "XTB", "costo": 118.60, "cantidad": 3, "monto": 355.80, "comision": 3.50, "costo_total": 359.30},
        {"id": 14, "fecha": "18 Ago 2026", "accion": "FONDO DE INVERSIÓN COTIZADO ETF", "broker": "MERCAPITAL", "costo": 1.06, "cantidad": 200, "monto": 212.00, "comision": 10.00, "costo_total": 222.00},
        {"id": 15, "fecha": "06 Ago 2026", "accion": "AMAZON", "broker": "XTB", "costo": 176.20, "cantidad": 2, "monto": 352.40, "comision": 3.50, "costo_total": 355.90},
    ]


class RepositorioMemoria:
    """Almacén en memoria con estado por usuario y reinicio determinista para pruebas."""

    def __init__(self) -> None:
        self.espacios: Dict[str, EspacioFinanciero] = {}
        self.indice_correo: Dict[str, str] = {}
        self.tokens_revocados: Set[str] = set()
        self.contador_usuarios: int = 128
        self.reiniciar()

    def reiniciar(self) -> None:
        """Restaura el almacén al estado inicial de demostración."""
        self.espacios.clear()
        self.indice_correo.clear()
        self.tokens_revocados.clear()
        self.contador_usuarios = 128

        usuario_demo = DatosUsuario(
            id="FIN 2026 00128",
            nombre="Usuario1",
            primer_nombre="Steven",
            apellido="Guarnizo",
            correo="usuario@gmail.com",
            contrasena_hash=hashear_contrasena("Cents2026"),
            telefono="+593 99 000 0000",
            tipo_cuenta="Personal",
            fecha_registro="15 de octubre de 2026",
            moneda="USD ($)",
            idioma="Español (ES)",
            tema="claro",
            iniciales="SG",
        )
        gastos = _gastos_semilla()
        ingresos = _ingresos_semilla()
        presupuestos = _presupuestos_semilla()
        inv_fija = _inversiones_fija_semilla()
        inv_var = _inversiones_variable_semilla()

        espacio = EspacioFinanciero(
            usuario=usuario_demo,
            categorias=list(CATEGORIAS_GASTO_DEFECTO),
            gastos=gastos,
            ingresos=ingresos,
            presupuestos=presupuestos,
            inversiones_renta_fija=inv_fija,
            inversiones_renta_variable=inv_var,
            presupuesto_total=2000.00,
            total_gastado=1245.80,
            total_ingresado=1245.80,
            gasto_promedio_diario=41.53,
            ingreso_promedio_diario=46.53,
            ingreso_mes_actual=1415.00,
            secuencias={
                "gasto": len(gastos) + 1,
                "ingreso": len(ingresos) + 1,
                "presupuesto": len(presupuestos) + 1,
                "renta_fija": len(inv_fija) + 1,
                "renta_variable": len(inv_var) + 1,
            },
        )
        self.espacios[usuario_demo.id] = espacio
        self.indice_correo[usuario_demo.correo.lower()] = usuario_demo.id

    def obtener_espacio_por_id(self, user_id: str) -> Optional[EspacioFinanciero]:
        return self.espacios.get(user_id)

    def obtener_espacio_por_correo(self, correo: str) -> Optional[EspacioFinanciero]:
        uid = self.indice_correo.get(correo.strip().lower())
        return self.espacios.get(uid) if uid else None

    def obtener_espacio_demo(self) -> EspacioFinanciero:
        return self.espacios["FIN 2026 00128"]

    def crear_usuario(self, nombre_completo: str, correo: str, contrasena: str) -> EspacioFinanciero:
        self.contador_usuarios += 1
        uid = f"FIN 2026 {self.contador_usuarios:05d}"
        partes = nombre_completo.strip().split(" ", 1)
        primer_nombre = partes[0]
        apellido = partes[1] if len(partes) > 1 else ""
        usuario = DatosUsuario(
            id=uid,
            nombre=nombre_completo.strip(),
            primer_nombre=primer_nombre,
            apellido=apellido,
            correo=correo.strip().lower(),
            contrasena_hash=hashear_contrasena(contrasena),
            fecha_registro=formatear_fecha(date.today()),
            iniciales=calcular_iniciales(primer_nombre, apellido),
        )
        espacio = EspacioFinanciero(
            usuario=usuario,
            categorias=deepcopy(CATEGORIAS_GASTO_DEFECTO),
            gasto_promedio_diario=0.0,
            ingreso_promedio_diario=0.0,
            ingreso_mes_actual=0.0,
        )
        self.espacios[uid] = espacio
        self.indice_correo[usuario.correo] = uid
        return espacio

    def actualizar_correo_indice(self, correo_anterior: str, correo_nuevo: str, user_id: str) -> None:
        self.indice_correo.pop(correo_anterior.strip().lower(), None)
        self.indice_correo[correo_nuevo.strip().lower()] = user_id

    def siguiente_id(self, espacio: EspacioFinanciero, clave: str) -> int:
        actual = espacio.secuencias.get(clave, 1)
        espacio.secuencias[clave] = actual + 1
        return actual


repositorio = RepositorioMemoria()
