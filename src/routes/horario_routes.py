from flask import Blueprint, request, jsonify, make_response
from ..repositories.horario_repository import HorarioRepository

horario_bp = Blueprint("horario_bp", __name__)
repo = HorarioRepository()


@horario_bp.route("/", methods=["GET"])
def list_horarios():
    page = int(request.args.get("page", 1))
    per_page = int(request.args.get("per_page", 10))
    res = repo.get_all(page=page, per_page=per_page)
    return jsonify(res)


@horario_bp.route("/<int:entity_id>", methods=["GET"])
def get_horario(entity_id: int):
    row = repo.get_by_id(entity_id)
    if row is None:
        return make_response(jsonify({"error": "not found"}), 404)
    return jsonify(row)


@horario_bp.route("/", methods=["POST"])
def create_horario():
    data = request.get_json() or {}
    new_id = repo.create(data)
    return jsonify({"id": new_id}), 201


@horario_bp.route("/<int:entity_id>", methods=["PUT"])
def update_horario(entity_id: int):
    data = request.get_json() or {}
    cnt = repo.update(entity_id, data)
    return jsonify({"updated": cnt})


@horario_bp.route("/<int:entity_id>", methods=["DELETE"])
def delete_horario(entity_id: int):
    cnt = repo.delete(entity_id)
    return jsonify({"deleted": cnt})
