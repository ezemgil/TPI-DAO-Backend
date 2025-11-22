from flask import Blueprint, jsonify
from ..repositories.tipo_documento_repository import TipoDocumentoRepository

tipo_documento_bp = Blueprint("tipo_documento", __name__)


@tipo_documento_bp.route("/", methods=["GET"])
def get_tipos_documento():
    repo = TipoDocumentoRepository()
    tipos = repo.get_all(page=1, per_page=1000)
    return jsonify(tipos), 200
