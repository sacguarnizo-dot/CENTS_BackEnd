"""Aplicación principal Flask del backend CENTS."""

from flask import Blueprint, Flask, jsonify

from app.core.config import config
from app.core.errores import ErrorAPI
from app.repositories import reiniciar_repositorio
from app.routers import auth, categorias, consejos, gastos, ingresos, inversiones, presupuestos, usuario


def crear_app(sembrar_demo: bool = True) -> Flask:
    """Crea y configura la aplicación Flask lista para conectar con SQLite cuando se requiera."""
    aplicacion = Flask(__name__)
    aplicacion.json.ensure_ascii = False  # type: ignore[attr-defined]

    reiniciar_repositorio(sembrar_demo=sembrar_demo)

    api_bp = Blueprint("api", __name__, url_prefix=config.prefijo_api)
    for sub_bp in (
        auth.bp,
        usuario.bp,
        gastos.bp,
        ingresos.bp,
        presupuestos.bp,
        categorias.bp,
        inversiones.bp,
        consejos.bp,
    ):
        api_bp.register_blueprint(sub_bp)

    aplicacion.register_blueprint(api_bp)

    @aplicacion.errorhandler(ErrorAPI)
    def manejar_error_api(error: ErrorAPI):
        return jsonify({"detail": error.detail}), error.status_code

    @aplicacion.get("/")
    def inicio():
        return jsonify({
            "mensaje": "Bienvenido al Backend de CENTS",
            "estado": "Servidor funcionando correctamente",
            "framework": "Flask",
            "base_de_datos_conectada": config.conectar_bd,
            "esquema_sqlite_listo": True,
            "prefijo_api": config.prefijo_api,
        }), 200

    return aplicacion


app = crear_app()


if __name__ == "__main__":
    app.run(host=config.host, port=config.puerto, debug=True)
