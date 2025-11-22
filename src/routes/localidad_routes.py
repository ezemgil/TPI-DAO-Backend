from flask import Blueprint, request, jsonify, make_response
from ..services.localidad_service import LocalidadService

localidad_bp = Blueprint("localidad_bp", __name__)
service = LocalidadService()


@localidad_bp.route("/", methods=["GET"])
def list_localidades():
    page = int(request.args.get("page", 1))
    per_page = int(request.args.get("per_page", 10))
    res = service.get_all(page=page, per_page=per_page)
    return jsonify(res)


@localidad_bp.route("/<int:entity_id>", methods=["GET"])
def get_localidad(entity_id: int):
    row = service.get_by_id(entity_id)
    if row is None:
        return make_response(jsonify({"error": "not found"}), 404)
    return jsonify(row)
