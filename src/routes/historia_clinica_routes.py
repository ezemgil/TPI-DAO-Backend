from flask import Blueprint, request, jsonify, make_response
from ..services.historia_clinica_service import HistoriaClinicaService
from ..errors.exceptions import ValidationError


historia_clinica_bp = Blueprint("historia_clinica_bp", __name__)
service = HistoriaClinicaService()


@historia_clinica_bp.route("/", methods=["GET"])
def list_historias():
    page = int(request.args.get("page", 1))
    per_page = int(request.args.get("per_page", 10))
    pid = request.args.get("id_paciente")
    if not pid:
        raise ValidationError("se requiere el parámetro 'id_paciente'")
    try:
        pid_int = int(pid)
    except Exception:
        raise ValidationError("id_paciente inválido")

    res = service.get_all(page=page, per_page=per_page, id_paciente=pid_int)
    return jsonify(res)


@historia_clinica_bp.route("/<int:entity_id>", methods=["GET"])
def get_historia(entity_id: int):
    pid = request.args.get("id_paciente")
    if not pid:
        raise ValidationError("se requiere el parámetro 'id_paciente'")
    try:
        pid_int = int(pid)
    except Exception:
        raise ValidationError("id_paciente inválido")

    row = service.get_by_id(entity_id, id_paciente=pid_int)
    if row is None:
        return make_response(jsonify({"error": "not found"}), 404)
    return jsonify(row)


@historia_clinica_bp.route("/", methods=["POST"])
def create_historia():
    data = request.get_json() or {}
    new_id = service.create(data)
    return jsonify({"id": new_id}), 201


@historia_clinica_bp.route("/<int:entity_id>", methods=["PUT"])
def update_historia(entity_id: int):
    data = request.get_json() or {}
    cnt = service.update(entity_id, data)
    return jsonify({"updated": cnt})


@historia_clinica_bp.route("/<int:entity_id>", methods=["DELETE"])
def delete_historia(entity_id: int):
    cnt = service.delete(entity_id)
    return jsonify({"deleted": cnt})
