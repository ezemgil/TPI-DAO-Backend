from flask import Blueprint, request, jsonify, make_response
from ..services.paciente_service import PacienteService
from src.errors import ValidationError, ConflictError

paciente_bp = Blueprint("paciente_bp", __name__)
service = PacienteService()


@paciente_bp.route("/", methods=["GET"])
def list_pacientes():
    page = int(request.args.get("page", 1))
    per_page = int(request.args.get("per_page", 10))
    filters = {}
    for k, v in request.args.items():
        if k in ("page", "per_page"):
            continue
        filters[k] = v
    items = service.get_all(page=page, per_page=per_page, filters=filters or None)
    
    total = service.count(filters=filters or None)
    pages = (total + per_page - 1) // per_page
    
    return jsonify({
        "items": items,
        "total": total,
        "page": page,
        "per_page": per_page,
        "pages": pages
    })


@paciente_bp.route("/<int:entity_id>", methods=["GET"])
def get_paciente(entity_id: int):
    row = service.get_by_id(entity_id)
    if row is None:
        return make_response(jsonify({"error": "not found"}), 404)
    return jsonify(row)


@paciente_bp.route("/", methods=["POST"])
def create_paciente():
    data = request.get_json() or {}
    try:
        new_id = service.create(data)
        return jsonify({"id": new_id}), 201
    except ValidationError as e:
        return make_response(jsonify({"error": str(e)}), 400)
    except ConflictError as e:
        return make_response(jsonify({"error": str(e)}), 409)
    except Exception as e:
        return make_response(jsonify({"error": "internal error"}), 500)


@paciente_bp.route("/<int:entity_id>", methods=["PUT"])
def update_paciente(entity_id: int):
    data = request.get_json() or {}
    try:
        cnt = service.update(entity_id, data)
        return jsonify({"updated": cnt})
    except ValidationError as e:
        return make_response(jsonify({"error": str(e)}), 400)
    except ConflictError as e:
        return make_response(jsonify({"error": str(e)}), 409)
    except Exception:
        return make_response(jsonify({"error": "internal error"}), 500)


@paciente_bp.route("/<int:entity_id>", methods=["DELETE"])
def delete_paciente(entity_id: int):
    cnt = service.delete(entity_id)
    return jsonify({"deleted": cnt})
