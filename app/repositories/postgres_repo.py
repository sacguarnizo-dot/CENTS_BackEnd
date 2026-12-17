"""
CENTS - Repositorio PostgreSQL conectado a `Cents_DB`.

Implementa las operaciones CRUD sobre las 10 tablas de PostgreSQL:
`cuenta`, `perfil`, `categoria_ingresos`, `categoria_gastos`,
`transacciones_ingresos`, `transacciones_gastos`, `presupuestos`,
`inversion_renta_fija`, `inversion_renta_variable`, `consejo_financiero`.
"""

from datetime import date, datetime
from typing import Dict, List, Optional, Tuple

from psycopg.errors import ForeignKeyViolation, UniqueViolation

from app.core.seguridad import hashear_contrasena
from app.database import obtener_conexion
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


class RepositorioPostgreSQL:
    """Repositorio persistente sobre PostgreSQL (`Cents_DB`)."""

    def __init__(self, sembrar_demo: bool = True) -> None:
        self.tokens_revocados: set[str] = set()
        self._sembrar_si_vacio(sembrar_demo=sembrar_demo)

    # ------------------------------------------------------------------ helpers de mapeo
    @staticmethod
    def _a_cuenta(row: dict) -> Cuenta:
        return Cuenta(
            id_usuario=int(row["id_usuario"]),
            nombre_completo=str(row["nombre_completo"]),
            correo_electronico=str(row["correo_electronico"]),
            contrasena=str(row["contrasena"]),
            fecha_registro=str(row["fecha_registro"]),
        )

    @staticmethod
    def _a_perfil(row: dict) -> Perfil:
        return Perfil(
            id_perfil=int(row["id_perfil"]),
            id_usuario=int(row["id_usuario"]),
            telefono=str(row["telefono"] or ""),
            foto=str(row["foto"] or ""),
            moneda_principal=str(row["moneda_principal"] or "USD"),
            idioma=str(row["idioma"] or "es"),
            tema_apariencia=str(row["tema_apariencia"] or "light"),
        )

    @staticmethod
    def _a_gasto(row: dict) -> TransaccionGasto:
        return TransaccionGasto(
            id_trans_gas=int(row["id_trans_gas"]),
            id_usuario=int(row["id_usuario"]),
            id_cat_gas=int(row["id_cat_gas"]),
            metodo_pago=str(row["metodo_pago"] or "Tarjeta"),
            monto=float(row["monto"]),
            descripcion=str(row["descripcion"] or ""),
            fecha=str(row["fecha"]),
            nota=str(row["nota"] or ""),
            comprobante=str(row["comprobante"] or ""),
        )

    @staticmethod
    def _a_ingreso(row: dict) -> TransaccionIngreso:
        return TransaccionIngreso(
            id_trans_ing=int(row["id_trans_ing"]),
            id_usuario=int(row["id_usuario"]),
            id_cat_ing=int(row["id_cat_ing"]),
            metodo_pago=str(row["metodo_pago_ing"] or "Transferencia"),
            monto=float(row["monto_ing"]),
            descripcion=str(row["descripcion_ing"] or ""),
            fecha=str(row["fecha_ing"]),
            nota=str(row["nota_ing"] or ""),
            comprobante=str(row["comprobante_ing"] or ""),
        )

    @staticmethod
    def _a_presupuesto(row: dict) -> Presupuesto:
        return Presupuesto(
            id_presupuesto=int(row["id_presupuesto"]),
            id_usuario=int(row["id_usuario"]),
            id_cat_gas=int(row["id_cat_gas"]),
            nombre=str(row["nombre"]),
            monto_limite=float(row["monto_limite"]),
            periodo=str(row["periodo"] or "MENSUAL"),
            mes_inicio=str(row["mes_inicio"]),
            descripcion=str(row["descripcion_pre"] or ""),
        )

    @staticmethod
    def _a_inversion_fija(row: dict) -> InversionRentaFija:
        return InversionRentaFija(
            id_inversion_rf=int(row["id_inversion_rf"]),
            id_usuario=int(row["id_usuario"]),
            fecha_inicio=str(row["fecha_inicio"]),
            instrumento=str(row["instrumento"]),
            entidad=str(row["entidad"]),
            plazo_dias=int(row["plazo_dias"]),
            tasa_interes=float(row["tasa_interes"]),
            capital_invertido=float(row["capital_invertido"]),
            comision=float(row["comision"] or 0.0),
            costo_operacion=float(row["costo_operacion"]),
            estado=str(row["estado"] or "ACTIVA"),
        )

    @staticmethod
    def _a_inversion_variable(row: dict) -> InversionRentaVariable:
        return InversionRentaVariable(
            id_inversion_rv=int(row["id_inversion_rv"]),
            id_usuario=int(row["id_usuario"]),
            fecha_operacion=str(row["fecha_operacion"]),
            accion=str(row["accion"]),
            ticker=str(row["ticker"]),
            broker_entidad=str(row["broker_entidad"] or ""),
            cantidad=float(row["cantidad"]),
            precio_unitario=float(row["precio_unitario"]),
            comision=float(row["comision"] or 0.0),
            costo_total=float(row["costo_total"]),
            estado=str(row["estado"] or "ACTIVA"),
        )

    # ------------------------------------------------------------------ semillas
    def _sembrar_si_vacio(self, sembrar_demo: bool) -> None:
        with obtener_conexion() as conn:
            total_consejos = conn.execute("SELECT COUNT(*) AS n FROM consejo_financiero").fetchone()["n"]
            if total_consejos == 0:
                consejos = [
                    ("Revisa tus gastos semanales", "Dedica 10 minutos cada domingo a revisar tus consumos y evitar fugas hormiga.", True),
                    ("Automatiza tu ahorro", "Aparta un porcentaje fijo apenas recibas tus ingresos principales.", True),
                    ("Controla los gastos hormiga", "Pequeños cafés o suscripciones olvidadas suman al final del mes.", True),
                    ("Crea un fondo de emergencia", "Reserva entre 3 y 6 meses de gastos esenciales en renta fija líquida.", True),
                ]
                for titulo, contenido, activo in consejos:
                    conn.execute(
                        "INSERT INTO consejo_financiero (id_cat_gas, titulo, contenido, activo) VALUES (NULL, %s, %s, %s)",
                        (titulo[:80], contenido, activo),
                    )

            if not sembrar_demo:
                return

            total_cuentas = conn.execute("SELECT COUNT(*) AS n FROM cuenta").fetchone()["n"]
            if total_cuentas > 0:
                return

        cuenta, _ = self.crear_cuenta_y_perfil(
            nombre_completo="Steven Guarnizo",
            correo_electronico="usuario@gmail.com",
            contrasena_hash=hashear_contrasena("Cents2026!"),
            telefono="+593 99 000 0000",
            fecha_registro="2026-10-15 10:00:00",
        )
        uid = cuenta.id_usuario
        primero = date.today().replace(day=1).isoformat()

        for f, desc, cat, met, monto in (
            (primero, "Supermercado semanal", "Alimentación", "Tarjeta", 86.50),
            (primero, "Internet hogar", "Servicios", "Transferencia", 35.00),
            (primero, "Pago de arriendo", "Vivienda", "Transferencia", 350.00),
            (primero, "Gasolina", "Transporte", "Tarjeta", 40.00),
            (primero, "Cena con amigos", "Entretenimiento", "Tarjeta", 28.50),
        ):
            self.crear_gasto(uid, fecha=f, descripcion=desc, categoria=cat, metodo_pago=met, monto=monto)

        for f, desc, cat, met, monto in (
            (primero, "Salario quincenal", "Salario", "Transferencia", 1200.00),
            (primero, "Proyecto freelance", "Freelance", "Depósito", 215.00),
        ):
            self.crear_ingreso(uid, fecha=f, descripcion=desc, categoria=cat, metodo_pago=met, monto=monto)

        for cat, lim in (
            ("Alimentación", 250.0),
            ("Transporte", 120.0),
            ("Vivienda", 500.0),
            ("Salud", 100.0),
            ("Entretenimiento", 100.0),
            ("Servicios", 200.0),
        ):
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
        correo_norm = correo_electronico.strip().lower()[:50]
        nombre_limpio = nombre_completo.strip()[:50]
        fecha = fecha_registro or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with obtener_conexion() as conn:
            existente = conn.execute(
                "SELECT 1 FROM cuenta WHERE LOWER(correo_electronico) = LOWER(%s)",
                (correo_norm,),
            ).fetchone()
            if existente is not None:
                raise ValueError("Ya existe una cuenta registrada con ese correo electrónico.")

            try:
                fila_c = conn.execute(
                    """
                    INSERT INTO cuenta (nombre_completo, correo_electronico, contrasena, fecha_registro)
                    VALUES (%s, %s, %s, %s)
                    RETURNING id_usuario, nombre_completo, correo_electronico, contrasena, fecha_registro
                    """,
                    (nombre_limpio, correo_norm, contrasena_hash, fecha),
                ).fetchone()
            except UniqueViolation as exc:
                raise ValueError("Ya existe una cuenta registrada con ese correo electrónico.") from exc

            uid = int(fila_c["id_usuario"])
            fila_p = conn.execute(
                """
                INSERT INTO perfil (id_usuario, telefono, foto, moneda_principal, idioma, tema_apariencia)
                VALUES (%s, %s, '', 'USD', 'es', 'light')
                RETURNING id_perfil, id_usuario, telefono, foto, moneda_principal, idioma, tema_apariencia
                """,
                (uid, telefono.strip()[:20]),
            ).fetchone()

            for nombre in CATEGORIAS_GASTO_DEFECTO:
                conn.execute(
                    "INSERT INTO categoria_gastos (id_usuario, nombre, color) VALUES (%s, %s, %s) ON CONFLICT DO NOTHING",
                    (uid, nombre[:30], COLORES_CATEGORIA_DEFECTO.get(nombre, "#3B82F6")),
                )
            for nombre in CATEGORIAS_INGRESO_DEFECTO:
                conn.execute(
                    "INSERT INTO categoria_ingresos (id_usuario, nombre, color) VALUES (%s, %s, %s) ON CONFLICT DO NOTHING",
                    (uid, nombre[:30], COLORES_CATEGORIA_DEFECTO.get(nombre, "#10B981")),
                )

        return self._a_cuenta(fila_c), self._a_perfil(fila_p)

    def obtener_cuenta_por_correo(self, correo: str) -> Optional[Cuenta]:
        with obtener_conexion() as conn:
            fila = conn.execute(
                """
                SELECT id_usuario, nombre_completo, correo_electronico, contrasena, fecha_registro
                FROM cuenta WHERE LOWER(correo_electronico) = LOWER(%s)
                """,
                (correo.strip(),),
            ).fetchone()
            return self._a_cuenta(fila) if fila else None

    def obtener_cuenta_y_perfil(self, id_usuario: int) -> Optional[Tuple[Cuenta, Perfil]]:
        with obtener_conexion() as conn:
            fila_c = conn.execute(
                "SELECT id_usuario, nombre_completo, correo_electronico, contrasena, fecha_registro FROM cuenta WHERE id_usuario = %s",
                (id_usuario,),
            ).fetchone()
            if fila_c is None:
                return None
            fila_p = conn.execute(
                "SELECT id_perfil, id_usuario, telefono, foto, moneda_principal, idioma, tema_apariencia FROM perfil WHERE id_usuario = %s",
                (id_usuario,),
            ).fetchone()
            if fila_p is None:
                fila_p = conn.execute(
                    """
                    INSERT INTO perfil (id_usuario, telefono, foto, moneda_principal, idioma, tema_apariencia)
                    VALUES (%s, '', '', 'USD', 'es', 'light')
                    RETURNING id_perfil, id_usuario, telefono, foto, moneda_principal, idioma, tema_apariencia
                    """,
                    (id_usuario,),
                ).fetchone()
            return self._a_cuenta(fila_c), self._a_perfil(fila_p)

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
        with obtener_conexion() as conn:
            fila_c = conn.execute(
                "SELECT id_usuario, nombre_completo, correo_electronico, contrasena, fecha_registro FROM cuenta WHERE id_usuario = %s",
                (id_usuario,),
            ).fetchone()
            if fila_c is None:
                return None

            if correo_electronico is not None:
                nuevo_correo = correo_electronico.strip().lower()[:50]
                otro = conn.execute(
                    "SELECT 1 FROM cuenta WHERE LOWER(correo_electronico) = LOWER(%s) AND id_usuario <> %s",
                    (nuevo_correo, id_usuario),
                ).fetchone()
                if otro is not None:
                    raise ValueError("Ya existe otra cuenta registrada con ese correo electrónico.")
                conn.execute("UPDATE cuenta SET correo_electronico = %s WHERE id_usuario = %s", (nuevo_correo, id_usuario))

            if nombre_completo is not None:
                conn.execute("UPDATE cuenta SET nombre_completo = %s WHERE id_usuario = %s", (nombre_completo.strip()[:50], id_usuario))

            if any(v is not None for v in (telefono, foto, moneda_principal, idioma, tema_apariencia)):
                sets = []
                params: List = []
                if telefono is not None:
                    sets.append("telefono = %s")
                    params.append(telefono.strip()[:20])
                if foto is not None:
                    sets.append("foto = %s")
                    params.append(foto)
                if moneda_principal is not None:
                    sets.append("moneda_principal = %s")
                    params.append(moneda_principal[:5])
                if idioma is not None:
                    sets.append("idioma = %s")
                    params.append(idioma[:5])
                if tema_apariencia is not None:
                    sets.append("tema_apariencia = %s")
                    params.append(tema_apariencia[:15])
                params.append(id_usuario)
                conn.execute(f"UPDATE perfil SET {', '.join(sets)} WHERE id_usuario = %s", tuple(params))

        return self.obtener_cuenta_y_perfil(id_usuario)

    def actualizar_contrasena(self, id_usuario: int, nueva_hash: str) -> bool:
        with obtener_conexion() as conn:
            res = conn.execute("UPDATE cuenta SET contrasena = %s WHERE id_usuario = %s", (nueva_hash, id_usuario))
            return res.rowcount > 0

    def revocar_token(self, token: str) -> None:
        if token:
            self.tokens_revocados.add(token)

    def token_esta_revocado(self, token: str) -> bool:
        return token in self.tokens_revocados

    # ------------------------------------------------------------------ categorías
    def listar_categorias_gasto(self, id_usuario: int) -> List[CategoriaGasto]:
        with obtener_conexion() as conn:
            filas = conn.execute(
                "SELECT id_cat_gas, id_usuario, nombre, color FROM categoria_gastos WHERE id_usuario = %s ORDER BY id_cat_gas",
                (id_usuario,),
            ).fetchall()
            return [CategoriaGasto(int(f["id_cat_gas"]), int(f["id_usuario"]), str(f["nombre"]), str(f["color"] or "#3B82F6")) for f in filas]

    def _obtener_o_crear_cat_gas_conn(self, conn, id_usuario: int, nombre: str) -> CategoriaGasto:
        limpio = (nombre or "Otros").strip()[:30]
        fila = conn.execute(
            "SELECT id_cat_gas, id_usuario, nombre, color FROM categoria_gastos WHERE id_usuario = %s AND LOWER(nombre) = LOWER(%s)",
            (id_usuario, limpio),
        ).fetchone()
        if fila is None:
            color = COLORES_CATEGORIA_DEFECTO.get(limpio, "#3B82F6")
            fila = conn.execute(
                """
                INSERT INTO categoria_gastos (id_usuario, nombre, color)
                VALUES (%s, %s, %s)
                RETURNING id_cat_gas, id_usuario, nombre, color
                """,
                (id_usuario, limpio, color),
            ).fetchone()
        return CategoriaGasto(int(fila["id_cat_gas"]), int(fila["id_usuario"]), str(fila["nombre"]), str(fila["color"] or "#3B82F6"))

    def obtener_o_crear_categoria_gasto(self, id_usuario: int, nombre: str) -> CategoriaGasto:
        with obtener_conexion() as conn:
            return self._obtener_o_crear_cat_gas_conn(conn, id_usuario, nombre)

    def crear_categoria_gasto(self, id_usuario: int, nombre: str, color: str = "#3B82F6") -> CategoriaGasto:
        limpio = nombre.strip()[:30]
        with obtener_conexion() as conn:
            existe = conn.execute(
                "SELECT 1 FROM categoria_gastos WHERE id_usuario = %s AND LOWER(nombre) = LOWER(%s)",
                (id_usuario, limpio),
            ).fetchone()
            if existe is not None:
                raise ValueError("Ya existe una categoría con ese nombre.")
            fila = conn.execute(
                """
                INSERT INTO categoria_gastos (id_usuario, nombre, color)
                VALUES (%s, %s, %s)
                RETURNING id_cat_gas, id_usuario, nombre, color
                """,
                (id_usuario, limpio, color[:30]),
            ).fetchone()
            return CategoriaGasto(int(fila["id_cat_gas"]), int(fila["id_usuario"]), str(fila["nombre"]), str(fila["color"] or "#3B82F6"))

    def eliminar_categoria_gasto(self, id_usuario: int, nombre: str) -> bool:
        limpio = nombre.strip()
        with obtener_conexion() as conn:
            fila = conn.execute(
                "SELECT id_cat_gas FROM categoria_gastos WHERE id_usuario = %s AND LOWER(nombre) = LOWER(%s)",
                (id_usuario, limpio),
            ).fetchone()
            if fila is None:
                return False
            id_cat = int(fila["id_cat_gas"])
            conn.execute("DELETE FROM presupuestos WHERE id_usuario = %s AND id_cat_gas = %s", (id_usuario, id_cat))

            # Conservar gastos existentes si la FK tiene ON DELETE RESTRICT
            tiene_gastos = conn.execute("SELECT 1 FROM transacciones_gastos WHERE id_cat_gas = %s LIMIT 1", (id_cat,)).fetchone()
            if tiene_gastos is not None:
                fallback = self._obtener_o_crear_cat_gas_conn(conn, id_usuario, "Otros")
                if fallback.id_cat_gas != id_cat:
                    conn.execute("UPDATE transacciones_gastos SET id_cat_gas = %s WHERE id_cat_gas = %s", (fallback.id_cat_gas, id_cat))

            try:
                conn.execute("DELETE FROM categoria_gastos WHERE id_cat_gas = %s", (id_cat,))
            except ForeignKeyViolation:
                return False
            return True

    def _obtener_o_crear_cat_ing_conn(self, conn, id_usuario: int, nombre: str) -> CategoriaIngreso:
        limpio = (nombre or "Salario").strip()[:30]
        fila = conn.execute(
            "SELECT id_cat_ing, id_usuario, nombre, color FROM categoria_ingresos WHERE id_usuario = %s AND LOWER(nombre) = LOWER(%s)",
            (id_usuario, limpio),
        ).fetchone()
        if fila is None:
            color = COLORES_CATEGORIA_DEFECTO.get(limpio, "#10B981")
            fila = conn.execute(
                """
                INSERT INTO categoria_ingresos (id_usuario, nombre, color)
                VALUES (%s, %s, %s)
                RETURNING id_cat_ing, id_usuario, nombre, color
                """,
                (id_usuario, limpio, color),
            ).fetchone()
        return CategoriaIngreso(int(fila["id_cat_ing"]), int(fila["id_usuario"]), str(fila["nombre"]), str(fila["color"] or "#10B981"))

    def obtener_o_crear_categoria_ingreso(self, id_usuario: int, nombre: str) -> CategoriaIngreso:
        with obtener_conexion() as conn:
            return self._obtener_o_crear_cat_ing_conn(conn, id_usuario, nombre)

    def crear_categoria_ingreso(self, id_usuario: int, nombre: str, color: str = "#10B981") -> CategoriaIngreso:
        limpio = nombre.strip()[:30]
        with obtener_conexion() as conn:
            existe = conn.execute(
                "SELECT 1 FROM categoria_ingresos WHERE id_usuario = %s AND LOWER(nombre) = LOWER(%s)",
                (id_usuario, limpio),
            ).fetchone()
            if existe is not None:
                raise ValueError("Ya existe una categoría de ingreso con ese nombre.")
            fila = conn.execute(
                """
                INSERT INTO categoria_ingresos (id_usuario, nombre, color)
                VALUES (%s, %s, %s)
                RETURNING id_cat_ing, id_usuario, nombre, color
                """,
                (id_usuario, limpio, color[:30]),
            ).fetchone()
            return CategoriaIngreso(int(fila["id_cat_ing"]), int(fila["id_usuario"]), str(fila["nombre"]), str(fila["color"] or "#10B981"))

    def nombre_categoria_gasto(self, id_cat_gas: int) -> str:
        with obtener_conexion() as conn:
            fila = conn.execute("SELECT nombre FROM categoria_gastos WHERE id_cat_gas = %s", (id_cat_gas,)).fetchone()
            return str(fila["nombre"]) if fila else "Otros"

    def nombre_categoria_ingreso(self, id_cat_ing: int) -> str:
        with obtener_conexion() as conn:
            fila = conn.execute("SELECT nombre FROM categoria_ingresos WHERE id_cat_ing = %s", (id_cat_ing,)).fetchone()
            return str(fila["nombre"]) if fila else "Otros"

    # ------------------------------------------------------------------ gastos
    def listar_gastos(self, id_usuario: int) -> List[TransaccionGasto]:
        with obtener_conexion() as conn:
            filas = conn.execute(
                """
                SELECT tg.id_trans_gas, cg.id_usuario, tg.id_cat_gas, tg.metodo_pago,
                       tg.monto, tg.descripcion, tg.fecha, tg.nota, tg.comprobante
                FROM transacciones_gastos tg
                JOIN categoria_gastos cg ON cg.id_cat_gas = tg.id_cat_gas
                WHERE cg.id_usuario = %s
                ORDER BY tg.fecha DESC, tg.id_trans_gas DESC
                """,
                (id_usuario,),
            ).fetchall()
            return [self._a_gasto(f) for f in filas]

    def obtener_gasto(self, id_usuario: int, id_trans_gas: int) -> Optional[TransaccionGasto]:
        with obtener_conexion() as conn:
            fila = conn.execute(
                """
                SELECT tg.id_trans_gas, cg.id_usuario, tg.id_cat_gas, tg.metodo_pago,
                       tg.monto, tg.descripcion, tg.fecha, tg.nota, tg.comprobante
                FROM transacciones_gastos tg
                JOIN categoria_gastos cg ON cg.id_cat_gas = tg.id_cat_gas
                WHERE cg.id_usuario = %s AND tg.id_trans_gas = %s
                """,
                (id_usuario, id_trans_gas),
            ).fetchone()
            return self._a_gasto(fila) if fila else None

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
        fecha_sql = fecha_ui_a_sql(fecha)
        with obtener_conexion() as conn:
            cat = self._obtener_o_crear_cat_gas_conn(conn, id_usuario, categoria or "Otros")
            fila = conn.execute(
                """
                INSERT INTO transacciones_gastos (id_cat_gas, metodo_pago, monto, descripcion, fecha, nota, comprobante)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                RETURNING id_trans_gas, %s::INTEGER AS id_usuario, id_cat_gas, metodo_pago, monto, descripcion, fecha, nota, comprobante
                """,
                (cat.id_cat_gas, metodo_pago[:20], float(monto), descripcion[:40], fecha_sql, nota, comprobante, id_usuario),
            ).fetchone()
            return self._a_gasto(fila)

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
        fecha_sql = fecha_ui_a_sql(fecha)
        with obtener_conexion() as conn:
            actual = conn.execute(
                """
                SELECT tg.id_trans_gas, tg.nota, tg.comprobante
                FROM transacciones_gastos tg
                JOIN categoria_gastos cg ON cg.id_cat_gas = tg.id_cat_gas
                WHERE cg.id_usuario = %s AND tg.id_trans_gas = %s
                """,
                (id_usuario, id_trans_gas),
            ).fetchone()
            if actual is None:
                return None
            cat = self._obtener_o_crear_cat_gas_conn(conn, id_usuario, categoria or "Otros")
            fila = conn.execute(
                """
                UPDATE transacciones_gastos
                SET id_cat_gas = %s, metodo_pago = %s, monto = %s, descripcion = %s, fecha = %s, nota = %s, comprobante = %s
                WHERE id_trans_gas = %s
                RETURNING id_trans_gas, %s::INTEGER AS id_usuario, id_cat_gas, metodo_pago, monto, descripcion, fecha, nota, comprobante
                """,
                (
                    cat.id_cat_gas,
                    metodo_pago[:20],
                    float(monto),
                    descripcion[:40],
                    fecha_sql,
                    actual["nota"] if nota is None else nota,
                    actual["comprobante"] if comprobante is None else comprobante,
                    id_trans_gas,
                    id_usuario,
                ),
            ).fetchone()
            return self._a_gasto(fila)

    def eliminar_gasto(self, id_usuario: int, id_trans_gas: int) -> bool:
        with obtener_conexion() as conn:
            res = conn.execute(
                """
                DELETE FROM transacciones_gastos tg
                USING categoria_gastos cg
                WHERE tg.id_cat_gas = cg.id_cat_gas AND cg.id_usuario = %s AND tg.id_trans_gas = %s
                """,
                (id_usuario, id_trans_gas),
            )
            return res.rowcount > 0

    # ------------------------------------------------------------------ ingresos
    def listar_ingresos(self, id_usuario: int) -> List[TransaccionIngreso]:
        with obtener_conexion() as conn:
            filas = conn.execute(
                """
                SELECT ti.id_trans_ing, ci.id_usuario, ti.id_cat_ing, ti.metodo_pago_ing,
                       ti.monto_ing, ti.descripcion_ing, ti.fecha_ing, ti.nota_ing, ti.comprobante_ing
                FROM transacciones_ingresos ti
                JOIN categoria_ingresos ci ON ci.id_cat_ing = ti.id_cat_ing
                WHERE ci.id_usuario = %s
                ORDER BY ti.fecha_ing DESC, ti.id_trans_ing DESC
                """,
                (id_usuario,),
            ).fetchall()
            return [self._a_ingreso(f) for f in filas]

    def obtener_ingreso(self, id_usuario: int, id_trans_ing: int) -> Optional[TransaccionIngreso]:
        with obtener_conexion() as conn:
            fila = conn.execute(
                """
                SELECT ti.id_trans_ing, ci.id_usuario, ti.id_cat_ing, ti.metodo_pago_ing,
                       ti.monto_ing, ti.descripcion_ing, ti.fecha_ing, ti.nota_ing, ti.comprobante_ing
                FROM transacciones_ingresos ti
                JOIN categoria_ingresos ci ON ci.id_cat_ing = ti.id_cat_ing
                WHERE ci.id_usuario = %s AND ti.id_trans_ing = %s
                """,
                (id_usuario, id_trans_ing),
            ).fetchone()
            return self._a_ingreso(fila) if fila else None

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
        fecha_sql = fecha_ui_a_sql(fecha)
        with obtener_conexion() as conn:
            cat = self._obtener_o_crear_cat_ing_conn(conn, id_usuario, categoria or "Salario")
            fila = conn.execute(
                """
                INSERT INTO transacciones_ingresos
                    (id_cat_ing, metodo_pago_ing, monto_ing, descripcion_ing, fecha_ing, nota_ing, comprobante_ing)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                RETURNING id_trans_ing, %s::INTEGER AS id_usuario, id_cat_ing,
                          metodo_pago_ing, monto_ing, descripcion_ing, fecha_ing, nota_ing, comprobante_ing
                """,
                (cat.id_cat_ing, metodo_pago[:20], float(monto), descripcion[:40], fecha_sql, nota, comprobante, id_usuario),
            ).fetchone()
            return self._a_ingreso(fila)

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
        fecha_sql = fecha_ui_a_sql(fecha)
        with obtener_conexion() as conn:
            actual = conn.execute(
                """
                SELECT ti.id_trans_ing, ti.nota_ing, ti.comprobante_ing
                FROM transacciones_ingresos ti
                JOIN categoria_ingresos ci ON ci.id_cat_ing = ti.id_cat_ing
                WHERE ci.id_usuario = %s AND ti.id_trans_ing = %s
                """,
                (id_usuario, id_trans_ing),
            ).fetchone()
            if actual is None:
                return None
            cat = self._obtener_o_crear_cat_ing_conn(conn, id_usuario, categoria or "Salario")
            fila = conn.execute(
                """
                UPDATE transacciones_ingresos
                SET id_cat_ing = %s, metodo_pago_ing = %s, monto_ing = %s, descripcion_ing = %s,
                    fecha_ing = %s, nota_ing = %s, comprobante_ing = %s
                WHERE id_trans_ing = %s
                RETURNING id_trans_ing, %s::INTEGER AS id_usuario, id_cat_ing,
                          metodo_pago_ing, monto_ing, descripcion_ing, fecha_ing, nota_ing, comprobante_ing
                """,
                (
                    cat.id_cat_ing,
                    metodo_pago[:20],
                    float(monto),
                    descripcion[:40],
                    fecha_sql,
                    actual["nota_ing"] if nota is None else nota,
                    actual["comprobante_ing"] if comprobante is None else comprobante,
                    id_trans_ing,
                    id_usuario,
                ),
            ).fetchone()
            return self._a_ingreso(fila)

    def eliminar_ingreso(self, id_usuario: int, id_trans_ing: int) -> bool:
        with obtener_conexion() as conn:
            res = conn.execute(
                """
                DELETE FROM transacciones_ingresos ti
                USING categoria_ingresos ci
                WHERE ti.id_cat_ing = ci.id_cat_ing AND ci.id_usuario = %s AND ti.id_trans_ing = %s
                """,
                (id_usuario, id_trans_ing),
            )
            return res.rowcount > 0

    # ------------------------------------------------------------------ presupuestos
    def listar_presupuestos(self, id_usuario: int) -> List[Presupuesto]:
        with obtener_conexion() as conn:
            filas = conn.execute(
                """
                SELECT id_presupuesto, id_usuario, id_cat_gas, nombre, monto_limite, periodo, mes_inicio, descripcion_pre
                FROM presupuestos WHERE id_usuario = %s ORDER BY id_presupuesto
                """,
                (id_usuario,),
            ).fetchall()
            return [self._a_presupuesto(f) for f in filas]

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
        inicio_sql = fecha_ui_a_sql(mes_inicio) if mes_inicio else date.today().replace(day=1).isoformat()
        per = periodo if periodo in ("SEMANAL", "QUINCENAL", "MENSUAL", "ANUAL") else "MENSUAL"
        with obtener_conexion() as conn:
            cat = self._obtener_o_crear_cat_gas_conn(conn, id_usuario, categoria)
            existe = conn.execute(
                "SELECT 1 FROM presupuestos WHERE id_usuario = %s AND id_cat_gas = %s",
                (id_usuario, cat.id_cat_gas),
            ).fetchone()
            if existe is not None:
                raise ValueError("Ya existe un presupuesto para esa categoría.")
            try:
                fila = conn.execute(
                    """
                    INSERT INTO presupuestos (id_usuario, id_cat_gas, nombre, monto_limite, periodo, mes_inicio, descripcion_pre)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    RETURNING id_presupuesto, id_usuario, id_cat_gas, nombre, monto_limite, periodo, mes_inicio, descripcion_pre
                    """,
                    (id_usuario, cat.id_cat_gas, (nombre.strip() or cat.nombre)[:40], float(monto_limite), per[:20], inicio_sql, descripcion),
                ).fetchone()
            except UniqueViolation as exc:
                raise ValueError("Ya existe un presupuesto para esa categoría.") from exc
            return self._a_presupuesto(fila)

    def actualizar_limites_presupuesto(self, id_usuario: int, limites: Dict[str, float]) -> List[Presupuesto]:
        limites_norm = {k.strip().lower(): float(v) for k, v in limites.items() if v is not None and float(v) > 0}
        with obtener_conexion() as conn:
            filas = conn.execute(
                """
                SELECT p.id_presupuesto, cg.nombre AS categoria
                FROM presupuestos p
                JOIN categoria_gastos cg ON cg.id_cat_gas = p.id_cat_gas
                WHERE p.id_usuario = %s
                """,
                (id_usuario,),
            ).fetchall()
            for fila in filas:
                clave = str(fila["categoria"]).strip().lower()
                if clave in limites_norm:
                    conn.execute(
                        "UPDATE presupuestos SET monto_limite = %s WHERE id_presupuesto = %s",
                        (limites_norm[clave], int(fila["id_presupuesto"])),
                    )
        return self.listar_presupuestos(id_usuario)

    def eliminar_presupuesto_por_categoria(self, id_usuario: int, categoria: str) -> bool:
        with obtener_conexion() as conn:
            res = conn.execute(
                """
                DELETE FROM presupuestos p
                USING categoria_gastos cg
                WHERE p.id_cat_gas = cg.id_cat_gas
                  AND p.id_usuario = %s
                  AND LOWER(cg.nombre) = LOWER(%s)
                """,
                (id_usuario, categoria.strip()),
            )
            return res.rowcount > 0

    # ------------------------------------------------------------------ inversiones
    def listar_inversiones_fijas(self, id_usuario: int) -> List[InversionRentaFija]:
        with obtener_conexion() as conn:
            filas = conn.execute(
                """
                SELECT id_inversion_rf, id_usuario, fecha_inicio, instrumento, entidad,
                       plazo_dias, tasa_interes, capital_invertido, comision, costo_operacion, estado
                FROM inversion_renta_fija
                WHERE id_usuario = %s
                ORDER BY fecha_inicio DESC, id_inversion_rf DESC
                """,
                (id_usuario,),
            ).fetchall()
            return [self._a_inversion_fija(f) for f in filas]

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
        fecha_sql = fecha_ui_a_sql(fecha_inicio)
        cap = float(capital_invertido)
        com = float(comision)
        costo = float(costo_operacion) if costo_operacion is not None else round(cap + com, 2)
        with obtener_conexion() as conn:
            fila = conn.execute(
                """
                INSERT INTO inversion_renta_fija
                    (id_usuario, fecha_inicio, instrumento, entidad, plazo_dias, tasa_interes,
                     capital_invertido, comision, costo_operacion, estado)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING id_inversion_rf, id_usuario, fecha_inicio, instrumento, entidad,
                          plazo_dias, tasa_interes, capital_invertido, comision, costo_operacion, estado
                """,
                (id_usuario, fecha_sql, instrumento[:80], entidad[:80], int(plazo_dias), float(tasa_interes), cap, com, costo, estado[:20]),
            ).fetchone()
            return self._a_inversion_fija(fila)

    def actualizar_inversion_fija(self, id_usuario: int, id_inversion_rf: int, **campos) -> Optional[InversionRentaFija]:
        with obtener_conexion() as conn:
            actual = conn.execute(
                "SELECT * FROM inversion_renta_fija WHERE id_usuario = %s AND id_inversion_rf = %s",
                (id_usuario, id_inversion_rf),
            ).fetchone()
            if actual is None:
                return None
            fecha_sql = fecha_ui_a_sql(campos["fecha_inicio"]) if campos.get("fecha_inicio") is not None else str(actual["fecha_inicio"])
            cap = float(campos["capital_invertido"]) if campos.get("capital_invertido") is not None else float(actual["capital_invertido"])
            com = float(actual["comision"] or 0.0)
            fila = conn.execute(
                """
                UPDATE inversion_renta_fija
                SET fecha_inicio = %s, instrumento = %s, entidad = %s, plazo_dias = %s,
                    tasa_interes = %s, capital_invertido = %s, costo_operacion = %s
                WHERE id_usuario = %s AND id_inversion_rf = %s
                RETURNING id_inversion_rf, id_usuario, fecha_inicio, instrumento, entidad,
                          plazo_dias, tasa_interes, capital_invertido, comision, costo_operacion, estado
                """,
                (
                    fecha_sql,
                    str(campos.get("instrumento") or actual["instrumento"])[:80],
                    str(campos.get("entidad") or actual["entidad"])[:80],
                    int(campos["plazo_dias"]) if campos.get("plazo_dias") is not None else int(actual["plazo_dias"]),
                    float(campos["tasa_interes"]) if campos.get("tasa_interes") is not None else float(actual["tasa_interes"]),
                    cap,
                    round(cap + com, 2),
                    id_usuario,
                    id_inversion_rf,
                ),
            ).fetchone()
            return self._a_inversion_fija(fila)

    def eliminar_inversion_fija(self, id_usuario: int, id_inversion_rf: int) -> bool:
        with obtener_conexion() as conn:
            res = conn.execute(
                "DELETE FROM inversion_renta_fija WHERE id_usuario = %s AND id_inversion_rf = %s",
                (id_usuario, id_inversion_rf),
            )
            return res.rowcount > 0

    def listar_inversiones_variables(self, id_usuario: int) -> List[InversionRentaVariable]:
        with obtener_conexion() as conn:
            filas = conn.execute(
                """
                SELECT id_inversion_rv, id_usuario, fecha_operacion, accion, ticker, broker_entidad,
                       cantidad, precio_unitario, comision, costo_total, estado
                FROM inversion_renta_variable
                WHERE id_usuario = %s
                ORDER BY fecha_operacion DESC, id_inversion_rv DESC
                """,
                (id_usuario,),
            ).fetchall()
            return [self._a_inversion_variable(f) for f in filas]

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
        fecha_sql = fecha_ui_a_sql(fecha_operacion)
        cant = float(cantidad)
        pu = float(precio_unitario)
        com = float(comision)
        total = float(costo_total) if costo_total is not None else round(cant * pu + com, 2)
        tk = (ticker or accion[:6].upper())[:10]
        with obtener_conexion() as conn:
            fila = conn.execute(
                """
                INSERT INTO inversion_renta_variable
                    (id_usuario, fecha_operacion, accion, ticker, broker_entidad,
                     cantidad, precio_unitario, comision, costo_total, estado)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING id_inversion_rv, id_usuario, fecha_operacion, accion, ticker, broker_entidad,
                          cantidad, precio_unitario, comision, costo_total, estado
                """,
                (id_usuario, fecha_sql, accion[:80], tk, broker_entidad[:80], cant, pu, com, total, estado[:20]),
            ).fetchone()
            return self._a_inversion_variable(fila)

    def actualizar_inversion_variable(self, id_usuario: int, id_inversion_rv: int, **campos) -> Optional[InversionRentaVariable]:
        with obtener_conexion() as conn:
            actual = conn.execute(
                "SELECT * FROM inversion_renta_variable WHERE id_usuario = %s AND id_inversion_rv = %s",
                (id_usuario, id_inversion_rv),
            ).fetchone()
            if actual is None:
                return None
            fecha_sql = fecha_ui_a_sql(campos["fecha_operacion"]) if campos.get("fecha_operacion") is not None else str(actual["fecha_operacion"])
            accion = str(campos.get("accion") or actual["accion"])[:80]
            tk = str(campos.get("ticker") or actual["ticker"] or accion[:6].upper())[:10]
            fila = conn.execute(
                """
                UPDATE inversion_renta_variable
                SET fecha_operacion = %s, accion = %s, ticker = %s, broker_entidad = %s,
                    cantidad = %s, precio_unitario = %s, comision = %s, costo_total = %s
                WHERE id_usuario = %s AND id_inversion_rv = %s
                RETURNING id_inversion_rv, id_usuario, fecha_operacion, accion, ticker, broker_entidad,
                          cantidad, precio_unitario, comision, costo_total, estado
                """,
                (
                    fecha_sql,
                    accion,
                    tk,
                    str(campos.get("broker_entidad") or actual["broker_entidad"] or "")[:80],
                    float(campos["cantidad"]) if campos.get("cantidad") is not None else float(actual["cantidad"]),
                    float(campos["precio_unitario"]) if campos.get("precio_unitario") is not None else float(actual["precio_unitario"]),
                    float(campos["comision"]) if campos.get("comision") is not None else float(actual["comision"] or 0.0),
                    float(campos["costo_total"]) if campos.get("costo_total") is not None else float(actual["costo_total"]),
                    id_usuario,
                    id_inversion_rv,
                ),
            ).fetchone()
            return self._a_inversion_variable(fila)

    def eliminar_inversion_variable(self, id_usuario: int, id_inversion_rv: int) -> bool:
        with obtener_conexion() as conn:
            res = conn.execute(
                "DELETE FROM inversion_renta_variable WHERE id_usuario = %s AND id_inversion_rv = %s",
                (id_usuario, id_inversion_rv),
            )
            return res.rowcount > 0

    # ------------------------------------------------------------------ consejos
    def listar_consejos_activos(self) -> List[ConsejoFinanciero]:
        with obtener_conexion() as conn:
            filas = conn.execute(
                "SELECT id_consejo, id_cat_gas, titulo, contenido, activo FROM consejo_financiero WHERE activo = TRUE ORDER BY id_consejo"
            ).fetchall()
            return [
                ConsejoFinanciero(
                    id_consejo=int(f["id_consejo"]),
                    id_cat_gas=int(f["id_cat_gas"]) if f["id_cat_gas"] is not None else None,
                    titulo=str(f["titulo"]),
                    contenido=str(f["contenido"]),
                    activo=1 if f["activo"] else 0,
                )
                for f in filas
            ]

    # ------------------------------------------------------------------ limpieza tests
    def eliminar_cuenta_por_correo(self, correo: str) -> None:
        with obtener_conexion() as conn:
            fila = conn.execute(
                "SELECT id_usuario FROM cuenta WHERE LOWER(correo_electronico) = LOWER(%s)",
                (correo.strip(),),
            ).fetchone()
            if fila is None:
                return
            uid = int(fila["id_usuario"])
            conn.execute(
                """
                DELETE FROM transacciones_gastos tg
                USING categoria_gastos cg
                WHERE tg.id_cat_gas = cg.id_cat_gas AND cg.id_usuario = %s
                """,
                (uid,),
            )
            conn.execute(
                """
                DELETE FROM transacciones_ingresos ti
                USING categoria_ingresos ci
                WHERE ti.id_cat_ing = ci.id_cat_ing AND ci.id_usuario = %s
                """,
                (uid,),
            )
            conn.execute("DELETE FROM cuenta WHERE id_usuario = %s", (uid,))
