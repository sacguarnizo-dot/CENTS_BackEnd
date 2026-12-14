"""Repositorios del sistema CENTS (en memoria sobre el esquema SQLite listo para conectar)."""

from app.repositories.repositorio_esquema import RepositorioMemoriaEsquema

repo = RepositorioMemoriaEsquema(sembrar_demo=True)


def reiniciar_repositorio(sembrar_demo: bool = True) -> RepositorioMemoriaEsquema:
    global repo
    repo = RepositorioMemoriaEsquema(sembrar_demo=sembrar_demo)
    return repo
