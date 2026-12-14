"""
CENTS - Consultas SQLite preparadas sobre `app/db/schema.sql`.

Este módulo deja listas las consultas SQL exactas para las 10 tablas de SQLite
(`cuenta`, `perfil`, `categoria_gastos`, `categoria_ingresos`,
`transacciones_gastos`, `transacciones_ingresos`, `presupuestos`,
`inversion_renta_fija`, `inversion_renta_variable`, `consejo_financiero`) para
cuando se active `config.conectar_bd = True`.
"""

import sqlite3
from typing import Any, Dict, List, Optional


def obtener_cuenta_por_correo_sql(conn: sqlite3.Connection, correo: str) -> Optional[sqlite3.Row]:
    return conn.execute(
        "SELECT id_usuario, nombre_completo, correo_electronico, contrasena, fecha_registro "
        "FROM cuenta WHERE LOWER(correo_electronico) = LOWER(?)",
        (correo.strip(),),
    ).fetchone()


def obtener_perfil_por_usuario_sql(conn: sqlite3.Connection, id_usuario: int) -> Optional[sqlite3.Row]:
    return conn.execute(
        "SELECT id_perfil, id_usuario, telefono, foto, moneda_principal, idioma, tema_apariencia "
        "FROM perfil WHERE id_usuario = ?",
        (id_usuario,),
    ).fetchone()


def listar_gastos_sql(conn: sqlite3.Connection, id_usuario: int) -> List[Dict[str, Any]]:
    filas = conn.execute(
        """
        SELECT tg.id_trans_gas, tg.id_usuario, tg.id_cat_gas, cg.nombre AS categoria,
               tg.metodo_pago, tg.monto, tg.descripcion, tg.fecha, tg.nota, tg.comprobante
        FROM transacciones_gastos tg
        JOIN categoria_gastos cg ON cg.id_cat_gas = tg.id_cat_gas
        WHERE tg.id_usuario = ?
        ORDER BY tg.fecha DESC, tg.id_trans_gas DESC
        """,
        (id_usuario,),
    ).fetchall()
    return [dict(fila) for fila in filas]


def listar_ingresos_sql(conn: sqlite3.Connection, id_usuario: int) -> List[Dict[str, Any]]:
    filas = conn.execute(
        """
        SELECT ti.id_trans_ing, ti.id_usuario, ti.id_cat_ing, ci.nombre AS categoria,
               ti.metodo_pago, ti.monto, ti.descripcion, ti.fecha, ti.nota, ti.comprobante
        FROM transacciones_ingresos ti
        JOIN categoria_ingresos ci ON ci.id_cat_ing = ti.id_cat_ing
        WHERE ti.id_usuario = ?
        ORDER BY ti.fecha DESC, ti.id_trans_ing DESC
        """,
        (id_usuario,),
    ).fetchall()
    return [dict(fila) for fila in filas]


def listar_presupuestos_sql(conn: sqlite3.Connection, id_usuario: int) -> List[Dict[str, Any]]:
    filas = conn.execute(
        """
        SELECT p.id_presupuesto, p.id_usuario, p.id_cat_gas, cg.nombre AS categoria,
               p.nombre, p.monto_limite, p.periodo, p.mes_inicio, p.descripcion
        FROM presupuestos p
        JOIN categoria_gastos cg ON cg.id_cat_gas = p.id_cat_gas
        WHERE p.id_usuario = ?
        """,
        (id_usuario,),
    ).fetchall()
    return [dict(fila) for fila in filas]
