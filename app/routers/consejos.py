"""Blueprint de consejos financieros (`consejo_financiero`)."""

import random
from flask import Blueprint, jsonify

from app import repositories

bp = Blueprint("consejos", __name__, url_prefix="/consejos")


@bp.get("")
def listar():
    consejos = [
        {"id": c.id_consejo, "titulo": c.titulo, "contenido": c.contenido, "id_cat_gas": c.id_cat_gas}
        for c in repositories.repo.listar_consejos_activos()
    ]
    return jsonify(consejos), 200


@bp.get("/diario")
def consejo_diario():
    activos = repositories.repo.listar_consejos_activos()
    if not activos:
        return jsonify({"titulo": "Planifica tus gastos", "contenido": "Registra tus gastos cada día."}), 200
    elegido = random.choice(activos)
    return jsonify({"id": elegido.id_consejo, "titulo": elegido.titulo, "contenido": elegido.contenido}), 200
