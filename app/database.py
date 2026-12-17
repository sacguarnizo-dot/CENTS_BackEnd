"""
CENTS - Pool de conexiones PostgreSQL para `Cents_DB`.
"""

import atexit
from contextlib import contextmanager
from typing import Iterator, Optional

import psycopg
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

from app.core.config import config

_pool: Optional[ConnectionPool] = None


def obtener_pool() -> ConnectionPool:
    """Inicializa bajo demanda el pool de conexiones a PostgreSQL."""
    global _pool
    if _pool is None:
        _pool = ConnectionPool(
            conninfo=config.dsn_postgres,
            min_size=1,
            max_size=10,
            kwargs={"row_factory": dict_row},
            open=True,
        )
    return _pool


def cerrar_pool() -> None:
    global _pool
    if _pool is not None:
        _pool.close()
        _pool = None


atexit.register(cerrar_pool)


@contextmanager
def obtener_conexion() -> Iterator[psycopg.Connection]:
    """Entrega una conexión del pool con commit/rollback automático."""
    with obtener_pool().connection() as conn:
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
