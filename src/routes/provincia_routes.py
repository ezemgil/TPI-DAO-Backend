from flask import Blueprint, request, jsonify, make_response
from ..services.provincia_service import ProvinciaService

provincia_bp = Blueprint("provincia_bp", __name__)
service = ProvinciaService()


@provincia_bp.route("/", methods=["GET"])
def list_provincias():
    page = int(request.args.get("page", 1))
    per_page = int(request.args.get("per_page", 10))
    res = service.get_all(page=page, per_page=per_page)
    return jsonify(res)


@provincia_bp.route("/<int:entity_id>", methods=["GET"])
def get_provincia(entity_id: int):
    row = service.get_by_id(entity_id)
    if row is None:
        return make_response(jsonify({"error": "not found"}), 404)
    return jsonify(row)
