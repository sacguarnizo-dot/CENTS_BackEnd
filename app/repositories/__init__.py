"""Repositorios del sistema CENTS (PostgreSQL `Cents_DB` o memoria para pruebas)."""

from app.repositories.postgres_repo import RepositorioPostgreSQL
from app.repositories.repositorio_esquema import RepositorioMemoriaEsquema

repo = None


def reiniciar_repositorio(sembrar_demo: bool = True, usar_bd: bool = True):
    global repo
    if usar_bd:
        repo = RepositorioPostgreSQL(sembrar_demo=sembrar_demo)
    else:
        repo = RepositorioMemoriaEsquema(sembrar_demo=sembrar_demo)
    return repo
