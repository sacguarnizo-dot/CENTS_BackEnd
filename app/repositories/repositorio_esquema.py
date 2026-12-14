"""
CENTS - Repositorio en memoria estructurado exactamente como `schema.sql`.

Mantiene colecciones equivalentes a las 10 tablas de SQLite (`cuenta`, `perfil`,
`categoria_ingresos`, `categoria_gastos`, `transacciones_ingresos`,
`transacciones_gastos`, `presupuestos`, `inversion_renta_fija`,
`inversion_renta_variable`, `consejo_financiero`) sin abrir conexión a BD.
"""

from datetime import date, datetime
from typing import Dict, List, Optional, Tuple

from app.core.seguridad import hashear_contrasena
from app.models.entidades import (
    CATEGORIAS_GASTO_DEFECTO,
    CATEGORIAS_INGRESO_DEFECTO,
    COLORES_CATEGORIA_DEFECTO,
    CategoriaGasto,
    CategoriaIngreso,
    ConsejoFinanciero,
    Cuenta,
    InversionRentaFija,
    InversionRentaVariable,
    Perfil,
    Presupuesto,
    TransaccionGasto,
    TransaccionIngreso,
    fecha_ui_a_sql,
)


class RepositorioMemoriaEsquema:
    """Almacén en memoria compatible 1:1 con las tablas y columnas de `schema.sql`."""

    def __init__(self, sembrar_demo: bool = True) -> None:
        self.cuenta: Dict[int, Cuenta] = {}
        self.perfil: Dict[int, Perfil] = {}
        self.categoria_gastos: Dict[int, CategoriaGasto] = {}
        self.categoria_ingresos: Dict[int, CategoriaIngreso] = {}
        self.transacciones_gastos: Dict[int, TransaccionGasto] = {}
        self.transacciones_ingresos: Dict[int, TransaccionIngreso] = {}
        self.presupuestos: Dict[int, Presupuesto] = {}
        self.inversion_renta_fija: Dict[int, InversionRentaFija] = {}
        self.inversion_renta_variable: Dict[int, InversionRentaVariable] = {}
        self.consejo_financiero: Dict[int, ConsejoFinanciero] = {}
        self.tokens_revocados: set[str] = set()

        self._seq: Dict[str, int] = {
            "cuenta": 0,
            "perfil": 0,
            "categoria_gastos": 0,
            "categoria_ingresos": 0,
            "transacciones_gastos": 0,
            "transacciones_ingresos": 0,
            "presupuestos": 0,
            "inversion_renta_fija": 0,
            "inversion_renta_variable": 0,
            "consejo_financiero": 0,
        }

        self._sembrar_consejos()
        if sembrar_demo:
            self._sembrar_usuario_demo()

    def _next_id(self, tabla: str) -> int:
        self._seq[tabla] += 1
        return self._seq[tabla]

    # ------------------------------------------------------------------ semillas
    def _sembrar_consejos(self) -> None:
        consejos = [
            ("Revisa tus gastos semanales", "Dedica 10 minutos cada domingo a revisar tus consumos y evitar fugas hormiga.", 1),
            ("Automatiza tu ahorro", "Aparta un porcentaje fijo apenas recibas tus ingresos principales.", 1),
            ("Controla los gastos hormiga", "Pequeños cafés o suscripciones olvidadas suman al final del mes.", 1),
            ("Crea un fondo de emergencia", "Reserva entre 3 y 6 meses de gastos esenciales en renta fija líquida.", 1),
        ]
        for titulo, contenido, activo in consejos:
            cid = self._next_id("consejo_financiero")
            self.consejo_financiero[cid] = ConsejoFinanciero(
                id_consejo=cid,
                id_cat_gas=None,
                titulo=titulo,
                contenido=contenido,
                activo=activo,
            )

    def _sembrar_categorias_defecto(self, id_usuario: int) -> None:
        for nombre in CATEGORIAS_GASTO_DEFECTO:
            self.crear_categoria_gasto(id_usuario, nombre, COLORES_CATEGORIA_DEFECTO.get(nombre, "#3B82F6"))
        for nombre in CATEGORIAS_INGRESO_DEFECTO:
            self.crear_categoria_ingreso(id_usuario, nombre, COLORES_CATEGORIA_DEFECTO.get(nombre, "#10B981"))

    def _sembrar_usuario_demo(self) -> None:
        cuenta, _ = self.crear_cuenta_y_perfil(
            nombre_completo="Steven Guarnizo",
            correo_electronico="usuario@gmail.com",
            contrasena_hash=hashear_contrasena("Cents2026!"),
            telefono="+593 99 000 0000",
            fecha_registro="2026-10-15 10:00:00",
        )
        uid = cuenta.id_usuario
        hoy = date.today()
        primero = hoy.replace(day=1).isoformat()

        gastos_demo = [
            (primero, "Supermercado semanal", "Alimentación", "Tarjeta", 86.50, "", ""),
            (primero, "Internet hogar", "Servicios", "Transferencia", 35.00, "", ""),
            (primero, "Pago de arriendo", "Vivienda", "Transferencia", 350.00, "", ""),
            (primero, "Gasolina", "Transporte", "Tarjeta", 40.00, "", ""),
            (primero, "Cena con amigos", "Entretenimiento", "Tarjeta", 28.50, "", ""),
        ]
        for f, desc, cat, met, monto, nota, comp in gastos_demo:
            self.crear_gasto(uid, fecha=f, descripcion=desc, categoria=cat, metodo_pago=met, monto=monto, nota=nota, comprobante=comp)

        ingresos_demo = [
            (primero, "Salario quincenal", "Salario", "Transferencia", 1200.00, "", ""),
            (primero, "Proyecto freelance", "Freelance", "Depósito", 215.00, "", ""),
        ]
        for f, desc, cat, met, monto, nota, comp in ingresos_demo:
            self.crear_ingreso(uid, fecha=f, descripcion=desc, categoria=cat, metodo_pago=met, monto=monto, nota=nota, comprobante=comp)

        for cat, lim in [("Alimentación", 250.0), ("Transporte", 120.0), ("Vivienda", 500.0), ("Salud", 100.0), ("Entretenimiento", 100.0), ("Servicios", 200.0)]:
            self.crear_presupuesto(uid, nombre=f"Presupuesto de {cat}", categoria=cat, monto_limite=lim)

        self.crear_inversion_fija(uid, fecha_inicio="2026-11-01", instrumento="Poliza de Acumulación", entidad="PRODUBANCO", plazo_dias=365, tasa_interes=7.0, capital_invertido=2000.0)
        self.crear_inversion_fija(uid, fecha_inicio="2026-10-30", instrumento="Certificado de Tesoreria", entidad="BCE", plazo_dias=90, tasa_interes=2.56, capital_invertido=2500.0)
        self.crear_inversion_variable(uid, fecha_operacion="2026-11-01", accion="ETF S&P 500", ticker="SPY", broker_entidad="XTB", cantidad=2, precio_unitario=512.10, comision=0.0, costo_total=1024.20)
        self.crear_inversion_variable(uid, fecha_operacion="2026-10-21", accion="TESLA", ticker="TSLA", broker_entidad="XTB", cantidad=2, precio_unitario=215.30, comision=3.50, costo_total=434.10)

    # ------------------------------------------------------------------ cuenta / perfil / tokens
    def crear_cuenta_y_perfil(
        self,
        nombre_completo: str,
        correo_electronico: str,
        contrasena_hash: str,
        telefono: str = "",
        fecha_registro: Optional[str] = None,
    ) -> Tuple[Cuenta, Perfil]:
        correo_norm = correo_electronico.strip().lower()
        for existente in self.cuenta.values():
            if existente.correo_electronico.lower() == correo_norm:
                raise ValueError("Ya existe una cuenta registrada con ese correo electrónico.")

        uid = self._next_id("cuenta")
        fecha = fecha_registro or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        c = Cuenta(
            id_usuario=uid,
            nombre_completo=nombre_completo.strip(),
            correo_electronico=correo_norm,
            contrasena=contrasena_hash,
            fecha_registro=fecha,
        )
        self.cuenta[uid] = c

        pid = self._next_id("perfil")
        p = Perfil(id_perfil=pid, id_usuario=uid, telefono=telefono.strip())
        self.perfil[uid] = p

        self._sembrar_categorias_defecto(uid)
        return c, p

    def obtener_cuenta_por_correo(self, correo: str) -> Optional[Cuenta]:
        objetivo = correo.strip().lower()
        return next((c for c in self.cuenta.values() if c.correo_electronico.lower() == objetivo), None)

    def obtener_cuenta_y_perfil(self, id_usuario: int) -> Optional[Tuple[Cuenta, Perfil]]:
        c = self.cuenta.get(id_usuario)
        p = self.perfil.get(id_usuario)
        if c is None or p is None:
            return None
        return c, p

    def actualizar_cuenta_y_perfil(
        self,
        id_usuario: int,
        *,
        nombre_completo: Optional[str] = None,
        correo_electronico: Optional[str] = None,
        telefono: Optional[str] = None,
        foto: Optional[str] = None,
        moneda_principal: Optional[str] = None,
        idioma: Optional[str] = None,
        tema_apariencia: Optional[str] = None,
    ) -> Optional[Tuple[Cuenta, Perfil]]:
        res = self.obtener_cuenta_y_perfil(id_usuario)
        if res is None:
            return None
        c, p = res
        if correo_electronico is not None:
            nuevo_correo = correo_electronico.strip().lower()
            for otro in self.cuenta.values():
                if otro.id_usuario != id_usuario and otro.correo_electronico.lower() == nuevo_correo:
                    raise ValueError("Ya existe otra cuenta registrada con ese correo electrónico.")
            c.correo_electronico = nuevo_correo
        if nombre_completo is not None:
            c.nombre_completo = nombre_completo.strip()
        if telefono is not None:
            p.telefono = telefono.strip()
        if foto is not None:
            p.foto = foto
        if moneda_principal is not None:
            p.moneda_principal = moneda_principal
        if idioma is not None:
            p.idioma = idioma
        if tema_apariencia is not None:
            p.tema_apariencia = tema_apariencia
        return c, p

    def actualizar_contrasena(self, id_usuario: int, nueva_hash: str) -> bool:
        c = self.cuenta.get(id_usuario)
        if c is None:
            return False
        c.contrasena = nueva_hash
        return True

    def revocar_token(self, token: str) -> None:
        if token:
            self.tokens_revocados.add(token)

    def token_esta_revocado(self, token: str) -> bool:
        return token in self.tokens_revocados

    # ------------------------------------------------------------------ categorías
    def listar_categorias_gasto(self, id_usuario: int) -> List[CategoriaGasto]:
        return [c for c in self.categoria_gastos.values() if c.id_usuario == id_usuario]

    def obtener_o_crear_categoria_gasto(self, id_usuario: int, nombre: str) -> CategoriaGasto:
        limpio = nombre.strip()
        for c in self.categoria_gastos.values():
            if c.id_usuario == id_usuario and c.nombre.lower() == limpio.lower():
                return c
        return self.crear_categoria_gasto(id_usuario, limpio)

    def crear_categoria_gasto(self, id_usuario: int, nombre: str, color: str = "#3B82F6") -> CategoriaGasto:
        limpio = nombre.strip()
        for c in self.categoria_gastos.values():
            if c.id_usuario == id_usuario and c.nombre.lower() == limpio.lower():
                raise ValueError("Ya existe una categoría con ese nombre.")
        cid = self._next_id("categoria_gastos")
        cat = CategoriaGasto(id_cat_gas=cid, id_usuario=id_usuario, nombre=limpio, color=color)
        self.categoria_gastos[cid] = cat
        return cat

    def eliminar_categoria_gasto(self, id_usuario: int, nombre: str) -> bool:
        objetivo = nombre.strip().lower()
        cat = next(
            (c for c in self.categoria_gastos.values() if c.id_usuario == id_usuario and c.nombre.lower() == objetivo),
            None,
        )
        if cat is None:
            return False
        del self.categoria_gastos[cat.id_cat_gas]
        # ON DELETE CASCADE sobre presupuestos
        for pid in [p.id_presupuesto for p in self.presupuestos.values() if p.id_usuario == id_usuario and p.id_cat_gas == cat.id_cat_gas]:
            del self.presupuestos[pid]
        return True

    def obtener_o_crear_categoria_ingreso(self, id_usuario: int, nombre: str) -> CategoriaIngreso:
        limpio = nombre.strip()
        for c in self.categoria_ingresos.values():
            if c.id_usuario == id_usuario and c.nombre.lower() == limpio.lower():
                return c
        return self.crear_categoria_ingreso(id_usuario, limpio)

    def crear_categoria_ingreso(self, id_usuario: int, nombre: str, color: str = "#10B981") -> CategoriaIngreso:
        limpio = nombre.strip()
        for c in self.categoria_ingresos.values():
            if c.id_usuario == id_usuario and c.nombre.lower() == limpio.lower():
                raise ValueError("Ya existe una categoría de ingreso con ese nombre.")
        cid = self._next_id("categoria_ingresos")
        cat = CategoriaIngreso(id_cat_ing=cid, id_usuario=id_usuario, nombre=limpio, color=color)
        self.categoria_ingresos[cid] = cat
        return cat

    def nombre_categoria_gasto(self, id_cat_gas: int) -> str:
        c = self.categoria_gastos.get(id_cat_gas)
        return c.nombre if c else "Otros"

    def nombre_categoria_ingreso(self, id_cat_ing: int) -> str:
        c = self.categoria_ingresos.get(id_cat_ing)
        return c.nombre if c else "Otros"

    # ------------------------------------------------------------------ gastos
    def listar_gastos(self, id_usuario: int) -> List[TransaccionGasto]:
        regs = [g for g in self.transacciones_gastos.values() if g.id_usuario == id_usuario]
        return sorted(regs, key=lambda g: (g.fecha, g.id_trans_gas), reverse=True)

    def obtener_gasto(self, id_usuario: int, id_trans_gas: int) -> Optional[TransaccionGasto]:
        g = self.transacciones_gastos.get(id_trans_gas)
        return g if g and g.id_usuario == id_usuario else None

    def crear_gasto(
        self,
        id_usuario: int,
        *,
        fecha: str,
        descripcion: str,
        categoria: str,
        metodo_pago: str,
        monto: float,
        nota: str = "",
        comprobante: str = "",
    ) -> TransaccionGasto:
        cat = self.obtener_o_crear_categoria_gasto(id_usuario, categoria or "Otros")
        gid = self._next_id("transacciones_gastos")
        g = TransaccionGasto(
            id_trans_gas=gid,
            id_usuario=id_usuario,
            id_cat_gas=cat.id_cat_gas,
            metodo_pago=metodo_pago,
            monto=float(monto),
            descripcion=descripcion,
            fecha=fecha_ui_a_sql(fecha),
            nota=nota,
            comprobante=comprobante,
        )
        self.transacciones_gastos[gid] = g
        return g

    def actualizar_gasto(
        self,
        id_usuario: int,
        id_trans_gas: int,
        *,
        fecha: str,
        descripcion: str,
        categoria: str,
        metodo_pago: str,
        monto: float,
        nota: Optional[str] = None,
        comprobante: Optional[str] = None,
    ) -> Optional[TransaccionGasto]:
        g = self.obtener_gasto(id_usuario, id_trans_gas)
        if g is None:
            return None
        cat = self.obtener_o_crear_categoria_gasto(id_usuario, categoria or "Otros")
        g.id_cat_gas = cat.id_cat_gas
        g.metodo_pago = metodo_pago
        g.monto = float(monto)
        g.descripcion = descripcion
        g.fecha = fecha_ui_a_sql(fecha)
        if nota is not None:
            g.nota = nota
        if comprobante is not None:
            g.comprobante = comprobante
        return g

    def eliminar_gasto(self, id_usuario: int, id_trans_gas: int) -> bool:
        g = self.obtener_gasto(id_usuario, id_trans_gas)
        if g is None:
            return False
        del self.transacciones_gastos[id_trans_gas]
        return True

    # ------------------------------------------------------------------ ingresos
    def listar_ingresos(self, id_usuario: int) -> List[TransaccionIngreso]:
        regs = [i for i in self.transacciones_ingresos.values() if i.id_usuario == id_usuario]
        return sorted(regs, key=lambda i: (i.fecha, i.id_trans_ing), reverse=True)

    def obtener_ingreso(self, id_usuario: int, id_trans_ing: int) -> Optional[TransaccionIngreso]:
        reg = self.transacciones_ingresos.get(id_trans_ing)
        return reg if reg and reg.id_usuario == id_usuario else None

    def crear_ingreso(
        self,
        id_usuario: int,
        *,
        fecha: str,
        descripcion: str,
        categoria: str,
        metodo_pago: str,
        monto: float,
        nota: str = "",
        comprobante: str = "",
    ) -> TransaccionIngreso:
        cat = self.obtener_o_crear_categoria_ingreso(id_usuario, categoria or "Salario")
        iid = self._next_id("transacciones_ingresos")
        reg = TransaccionIngreso(
            id_trans_ing=iid,
            id_usuario=id_usuario,
            id_cat_ing=cat.id_cat_ing,
            metodo_pago=metodo_pago,
            monto=float(monto),
            descripcion=descripcion,
            fecha=fecha_ui_a_sql(fecha),
            nota=nota,
            comprobante=comprobante,
        )
        self.transacciones_ingresos[iid] = reg
        return reg

    def actualizar_ingreso(
        self,
        id_usuario: int,
        id_trans_ing: int,
        *,
        fecha: str,
        descripcion: str,
        categoria: str,
        metodo_pago: str,
        monto: float,
        nota: Optional[str] = None,
        comprobante: Optional[str] = None,
    ) -> Optional[TransaccionIngreso]:
        reg = self.obtener_ingreso(id_usuario, id_trans_ing)
        if reg is None:
            return None
        cat = self.obtener_o_crear_categoria_ingreso(id_usuario, categoria or "Salario")
        reg.id_cat_ing = cat.id_cat_ing
        reg.metodo_pago = metodo_pago
        reg.monto = float(monto)
        reg.descripcion = descripcion
        reg.fecha = fecha_ui_a_sql(fecha)
        if nota is not None:
            reg.nota = nota
        if comprobante is not None:
            reg.comprobante = comprobante
        return reg

    def eliminar_ingreso(self, id_usuario: int, id_trans_ing: int) -> bool:
        reg = self.obtener_ingreso(id_usuario, id_trans_ing)
        if reg is None:
            return False
        del self.transacciones_ingresos[id_trans_ing]
        return True

    # ------------------------------------------------------------------ presupuestos
    def listar_presupuestos(self, id_usuario: int) -> List[Presupuesto]:
        return [p for p in self.presupuestos.values() if p.id_usuario == id_usuario]

    def crear_presupuesto(
        self,
        id_usuario: int,
        *,
        nombre: str,
        categoria: str,
        monto_limite: float,
        periodo: str = "MENSUAL",
        mes_inicio: Optional[str] = None,
        descripcion: str = "",
    ) -> Presupuesto:
        cat = self.obtener_o_crear_categoria_gasto(id_usuario, categoria)
        for p in self.presupuestos.values():
            if p.id_usuario == id_usuario and p.id_cat_gas == cat.id_cat_gas:
                raise ValueError("Ya existe un presupuesto para esa categoría.")
        pid = self._next_id("presupuestos")
        inicio_sql = fecha_ui_a_sql(mes_inicio) if mes_inicio else date.today().replace(day=1).isoformat()
        nuevo = Presupuesto(
            id_presupuesto=pid,
            id_usuario=id_usuario,
            id_cat_gas=cat.id_cat_gas,
            nombre=nombre.strip() or cat.nombre,
            monto_limite=float(monto_limite),
            periodo=periodo if periodo in ("SEMANAL", "QUINCENAL", "MENSUAL", "ANUAL") else "MENSUAL",
            mes_inicio=inicio_sql,
            descripcion=descripcion,
        )
        self.presupuestos[pid] = nuevo
        return nuevo

    def actualizar_limites_presupuesto(self, id_usuario: int, limites: Dict[str, float]) -> List[Presupuesto]:
        limites_norm = {k.strip().lower(): float(v) for k, v in limites.items() if v is not None and float(v) > 0}
        for p in self.presupuestos.values():
            if p.id_usuario != id_usuario:
                continue
            cat_nombre = self.nombre_categoria_gasto(p.id_cat_gas).lower()
            if cat_nombre in limites_norm:
                p.monto_limite = limites_norm[cat_nombre]
        return self.listar_presupuestos(id_usuario)

    def eliminar_presupuesto_por_categoria(self, id_usuario: int, categoria: str) -> bool:
        objetivo = categoria.strip().lower()
        eliminado = False
        for pid in [
            p.id_presupuesto
            for p in self.presupuestos.values()
            if p.id_usuario == id_usuario and self.nombre_categoria_gasto(p.id_cat_gas).lower() == objetivo
        ]:
            del self.presupuestos[pid]
            eliminado = True
        return eliminado

    # ------------------------------------------------------------------ inversiones
    def listar_inversiones_fijas(self, id_usuario: int) -> List[InversionRentaFija]:
        regs = [r for r in self.inversion_renta_fija.values() if r.id_usuario == id_usuario]
        return sorted(regs, key=lambda r: (r.fecha_inicio, r.id_inversion_rf), reverse=True)

    def crear_inversion_fija(
        self,
        id_usuario: int,
        *,
        fecha_inicio: str,
        instrumento: str,
        entidad: str,
        plazo_dias: int,
        tasa_interes: float,
        capital_invertido: float,
        comision: float = 0.0,
        costo_operacion: Optional[float] = None,
        estado: str = "ACTIVA",
    ) -> InversionRentaFija:
        iid = self._next_id("inversion_renta_fija")
        cap = float(capital_invertido)
        com = float(comision)
        reg = InversionRentaFija(
            id_inversion_rf=iid,
            id_usuario=id_usuario,
            fecha_inicio=fecha_ui_a_sql(fecha_inicio),
            instrumento=instrumento,
            entidad=entidad,
            plazo_dias=int(plazo_dias),
            tasa_interes=float(tasa_interes),
            capital_invertido=cap,
            comision=com,
            costo_operacion=float(costo_operacion) if costo_operacion is not None else round(cap + com, 2),
            estado=estado,
        )
        self.inversion_renta_fija[iid] = reg
        return reg

    def actualizar_inversion_fija(
        self,
        id_usuario: int,
        id_inversion_rf: int,
        **campos,
    ) -> Optional[InversionRentaFija]:
        reg = self.inversion_renta_fija.get(id_inversion_rf)
        if reg is None or reg.id_usuario != id_usuario:
            return None
        if "fecha_inicio" in campos and campos["fecha_inicio"] is not None:
            reg.fecha_inicio = fecha_ui_a_sql(campos["fecha_inicio"])
        if "instrumento" in campos and campos["instrumento"] is not None:
            reg.instrumento = str(campos["instrumento"])
        if "entidad" in campos and campos["entidad"] is not None:
            reg.entidad = str(campos["entidad"])
        if "plazo_dias" in campos and campos["plazo_dias"] is not None:
            reg.plazo_dias = int(campos["plazo_dias"])
        if "tasa_interes" in campos and campos["tasa_interes"] is not None:
            reg.tasa_interes = float(campos["tasa_interes"])
        if "capital_invertido" in campos and campos["capital_invertido"] is not None:
            reg.capital_invertido = float(campos["capital_invertido"])
            reg.costo_operacion = round(reg.capital_invertido + reg.comision, 2)
        return reg

    def eliminar_inversion_fija(self, id_usuario: int, id_inversion_rf: int) -> bool:
        reg = self.inversion_renta_fija.get(id_inversion_rf)
        if reg is None or reg.id_usuario != id_usuario:
            return False
        del self.inversion_renta_fija[id_inversion_rf]
        return True

    def listar_inversiones_variables(self, id_usuario: int) -> List[InversionRentaVariable]:
        regs = [r for r in self.inversion_renta_variable.values() if r.id_usuario == id_usuario]
        return sorted(regs, key=lambda r: (r.fecha_operacion, r.id_inversion_rv), reverse=True)

    def crear_inversion_variable(
        self,
        id_usuario: int,
        *,
        fecha_operacion: str,
        accion: str,
        ticker: str,
        broker_entidad: str,
        cantidad: float,
        precio_unitario: float,
        comision: float = 0.0,
        costo_total: Optional[float] = None,
        estado: str = "ACTIVA",
    ) -> InversionRentaVariable:
        iid = self._next_id("inversion_renta_variable")
        cant = float(cantidad)
        pu = float(precio_unitario)
        com = float(comision)
        reg = InversionRentaVariable(
            id_inversion_rv=iid,
            id_usuario=id_usuario,
            fecha_operacion=fecha_ui_a_sql(fecha_operacion),
            accion=accion,
            ticker=ticker or accion[:6].upper(),
            broker_entidad=broker_entidad,
            cantidad=cant,
            precio_unitario=pu,
            comision=com,
            costo_total=float(costo_total) if costo_total is not None else round(cant * pu + com, 2),
            estado=estado,
        )
        self.inversion_renta_variable[iid] = reg
        return reg

    def actualizar_inversion_variable(
        self,
        id_usuario: int,
        id_inversion_rv: int,
        **campos,
    ) -> Optional[InversionRentaVariable]:
        reg = self.inversion_renta_variable.get(id_inversion_rv)
        if reg is None or reg.id_usuario != id_usuario:
            return None
        if "fecha_operacion" in campos and campos["fecha_operacion"] is not None:
            reg.fecha_operacion = fecha_ui_a_sql(campos["fecha_operacion"])
        if "accion" in campos and campos["accion"] is not None:
            reg.accion = str(campos["accion"])
            if not campos.get("ticker"):
                reg.ticker = reg.accion[:6].upper()
        if "ticker" in campos and campos["ticker"] is not None:
            reg.ticker = str(campos["ticker"])
        if "broker_entidad" in campos and campos["broker_entidad"] is not None:
            reg.broker_entidad = str(campos["broker_entidad"])
        if "cantidad" in campos and campos["cantidad"] is not None:
            reg.cantidad = float(campos["cantidad"])
        if "precio_unitario" in campos and campos["precio_unitario"] is not None:
            reg.precio_unitario = float(campos["precio_unitario"])
        if "comision" in campos and campos["comision"] is not None:
            reg.comision = float(campos["comision"])
        if "costo_total" in campos and campos["costo_total"] is not None:
            reg.costo_total = float(campos["costo_total"])
        return reg

    def eliminar_inversion_variable(self, id_usuario: int, id_inversion_rv: int) -> bool:
        reg = self.inversion_renta_variable.get(id_inversion_rv)
        if reg is None or reg.id_usuario != id_usuario:
            return False
        del self.inversion_renta_variable[id_inversion_rv]
        return True

    # ------------------------------------------------------------------ consejos
    def listar_consejos_activos(self) -> List[ConsejoFinanciero]:
        return [c for c in self.consejo_financiero.values() if c.activo == 1]
