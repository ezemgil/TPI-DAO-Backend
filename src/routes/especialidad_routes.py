from flask import Blueprint, request, jsonify, make_response
from ..repositories.especialidad_repository import EspecialidadRepository

especialidad_bp = Blueprint("especialidad_bp", __name__)
repo = EspecialidadRepository()


@especialidad_bp.route("/", methods=["GET"])
def list_especialidades():
    page = int(request.args.get("page", 1))
    per_page = int(request.args.get("per_page", 10))
    items = repo.get_all(page=page, per_page=per_page)
    
    # Get total count for pagination
    total = repo.count()
    pages = (total + per_page - 1) // per_page
    
    return jsonify({
        "items": items,
        "total": total,
        "page": page,
        "per_page": per_page,
        "pages": pages
    })


@especialidad_bp.route("/<int:entity_id>", methods=["GET"])
def get_especialidad(entity_id: int):
    row = repo.get_by_id(entity_id)
    if row is None:
        return make_response(jsonify({"error": "not found"}), 404)
    return jsonify(row)


@especialidad_bp.route("/", methods=["POST"])
def create_especialidad():
    data = request.get_json() or {}
    new_id = repo.create(data)
    return jsonify({"id": new_id}), 201


@especialidad_bp.route("/<int:entity_id>", methods=["PUT"])
def update_especialidad(entity_id: int):
    data = request.get_json() or {}
    cnt = repo.update(entity_id, data)
    return jsonify({"updated": cnt})


@especialidad_bp.route("/<int:entity_id>", methods=["DELETE"])
def delete_especialidad(entity_id: int):
    cnt = repo.delete(entity_id)
    return jsonify({"deleted": cnt})
