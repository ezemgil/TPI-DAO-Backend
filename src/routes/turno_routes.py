from flask import Blueprint, request, jsonify, make_response
from ..services.turno_service import TurnoService
from src.errors import ValidationError, ConflictError
from src.utils.security import verify_action_token
from src import config

turno_bp = Blueprint("turno_bp", __name__)
service = TurnoService()


@turno_bp.route("/", methods=["GET"])
def list_turnos():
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


@turno_bp.route("/<int:entity_id>", methods=["GET"])
def get_turno(entity_id: int):
    row = service.get_by_id(entity_id)
    if row is None:
        return make_response(jsonify({"error": "not found"}), 404)
    return jsonify(row)


@turno_bp.route("/", methods=["POST"])
def create_turno():
    data = request.get_json() or {}
    try:
        new_id = service.create(data)
        return jsonify({"id": new_id}), 201
    except ValidationError as e:
        return make_response(jsonify({"error": str(e)}), 400)
    except ConflictError as e:
        return make_response(jsonify({"error": str(e)}), 409)
    except Exception:
        return make_response(jsonify({"error": "internal error"}), 500)


@turno_bp.route("/<int:entity_id>", methods=["PUT"])
def update_turno(entity_id: int):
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


@turno_bp.route("/<int:entity_id>/confirm", methods=["POST"])
def confirm_turno(entity_id: int):
    try:
        service.confirm_turno(entity_id)
        return jsonify({"message": "Turno confirmado exitosamente"})
    except ValidationError as e:
        return make_response(jsonify({"error": str(e)}), 400)
    except ConflictError as e:
        return make_response(jsonify({"error": str(e)}), 409)
    except Exception:
        return make_response(jsonify({"error": "internal error"}), 500)


@turno_bp.route("/<int:entity_id>/cancel", methods=["POST"])
def cancel_turno(entity_id: int):
    try:
        service.cancel_turno(entity_id)
        return jsonify({"message": "Turno cancelado exitosamente"})
    except ValidationError as e:
        return make_response(jsonify({"error": str(e)}), 400)
    except ConflictError as e:
        return make_response(jsonify({"error": str(e)}), 409)
    except Exception:
        return make_response(jsonify({"error": "internal error"}), 500)


@turno_bp.route("/<int:entity_id>/reprogram", methods=["POST"])
def reprogram_turno(entity_id: int):
    data = request.get_json() or {}
    nueva_fecha = data.get("fecha")
    nueva_hora = data.get("hora")
    
    if not nueva_fecha or not nueva_hora:
        return make_response(jsonify({"error": "fecha y hora son requeridos"}), 400)
    
    try:
        new_id = service.reprogramar_turno(entity_id, nueva_fecha, nueva_hora)
        return jsonify({"message": "Turno reprogramado exitosamente", "new_turno_id": new_id})
    except ValidationError as e:
        return make_response(jsonify({"error": str(e)}), 400)
    except ConflictError as e:
        return make_response(jsonify({"error": str(e)}), 409)
    except Exception:
        return make_response(jsonify({"error": "internal error"}), 500)


@turno_bp.route("/<int:entity_id>/mark-reprogramado", methods=["POST"])
def mark_reprogramado(entity_id: int):
    try:
        service.mark_reprogramado(entity_id)
        return jsonify({"message": "Turno marcado como reprogramado exitosamente"})
    except ValidationError as e:
        return make_response(jsonify({"error": str(e)}), 400)
    except ConflictError as e:
        return make_response(jsonify({"error": str(e)}), 409)
    except Exception:
        return make_response(jsonify({"error": "internal error"}), 500)


@turno_bp.route("/<int:entity_id>/atender", methods=["POST"])
def atender_turno(entity_id: int):
    try:
        service.atender_turno(entity_id)
        return jsonify({"message": "Turno marcado como atendido exitosamente"})
    except ValidationError as e:
        return make_response(jsonify({"error": str(e)}), 400)
    except ConflictError as e:
        return make_response(jsonify({"error": str(e)}), 409)
    except Exception:
        return make_response(jsonify({"error": "internal error"}), 500)


@turno_bp.route("/<int:entity_id>/action", methods=["GET", "POST"]) 
def action_turno(entity_id: int):
    action = request.args.get("action") or request.form.get("action")
    token = request.args.get("token") or request.form.get("token")
    if not action or not token:
        return make_response(jsonify({"error": "action and token required"}), 400)
    if not verify_action_token(token, entity_id, action):
        return make_response(jsonify({"error": "invalid or expired token"}), 403)

    try:
        if action == "confirm":
            service.confirm_turno(entity_id)
            return ("<html><body><h2>Turno confirmado</h2><p>Su turno ha sido confirmado. Gracias.</p></body></html>", 200)
        elif action == "cancel":
            service.cancel_turno(entity_id)
            return ("<html><body><h2>Turno cancelado</h2><p>Su turno ha sido cancelado. Contacte si necesita reprogramar.</p></body></html>", 200)
        elif action == "reprogram":
            app_url = config.SERVER_URL
            return (f"<html><body><h2>Reprogramar turno</h2><p>Para reprogramar su turno, por favor visite <a href=\"{app_url}\">el sistema</a> y siga las instrucciones.</p></body></html>", 200)
        elif action == "atender":
            service.atender_turno(entity_id)
            return ("<html><body><h2>Turno en atención</h2><p>El turno ha pasado a estado 'Atendido'.</p></body></html>", 200)
        elif action == "finalizar":
            # finalizar puede adjuntar una receta, pero desde enlace público preferimos solo marcar completado
            service.mark_completado(entity_id)
            return ("<html><body><h2>Atención finalizada</h2><p>Gracias por su visita.</p></body></html>", 200)
        else:
            return make_response(jsonify({"error": "unknown action"}), 400)
    except ValidationError as e:
        return make_response(jsonify({"error": str(e)}), 400)
    except ConflictError as e:
        return make_response(jsonify({"error": str(e)}), 409)
    except Exception:
        return make_response(jsonify({"error": "internal error"}), 500)
