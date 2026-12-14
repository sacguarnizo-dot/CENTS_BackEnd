"""
CENTS - Preparación de conexión y esquema SQLite (desconectado por defecto).

Contiene el esquema exacto de `app/db/schema.sql` y las utilidades listas para
abrir SQLite cuando se requiera conectar la base de datos. Mientras
`config.conectar_bd` sea False, no abre ni crea archivos `.db`.
"""

import os
import sqlite3
from contextlib import contextmanager
from typing import Iterator, Optional

from app.core.config import config

RUTA_ESQUEMA_SQL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "db", "schema.sql")


def cargar_esquema_sql() -> str:
    """Lee el DDL exacto desde `app/db/schema.sql`."""
    with open(RUTA_ESQUEMA_SQL, "r", encoding="utf-8") as archivo:
        return archivo.read()


ESQUEMA_SQL = cargar_esquema_sql()


def conectar_sqlite(ruta_bd: Optional[str] = None) -> sqlite3.Connection:
    """Crea una conexión SQLite lista con Row factory y foreign_keys activas."""
    destino = ruta_bd or config.ruta_bd
    conn = sqlite3.connect(destino, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def inicializar_esquema_sqlite(conn: sqlite3.Connection) -> None:
    """Ejecuta el DDL de `schema.sql` sobre una conexión SQLite abierta."""
    conn.executescript(ESQUEMA_SQL)
    conn.commit()


@contextmanager
def obtener_bd(ruta_bd: Optional[str] = None) -> Iterator[sqlite3.Connection]:
    """Context manager listo para conectar con SQLite cuando se habilite la BD."""
    if not config.conectar_bd:
        raise RuntimeError(
            "La conexión a la base de datos SQLite está desactivada intencionalmente "
            "(config.conectar_bd=False)."
        )
    conn = conectar_sqlite(ruta_bd)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
