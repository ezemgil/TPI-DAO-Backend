from flask import Blueprint, current_app, jsonify

from src.services.turno_service import TurnoService

email_bp = Blueprint("email_bp", __name__)


@email_bp.route("/send/recordatorio/<int:id_turno>", methods=["POST"])
def send_recordatorio(id_turno: int):
    svc = TurnoService()
    t = svc.get_by_id(id_turno)
    if not t:
        return jsonify({"error": "turno no encontrado"}), 404
    email_svc = current_app.extensions.get("email_service")
    if not email_svc:
        return jsonify({"error": "Email service no inicializado"}), 500
    try:
        email_svc.send_recordatorio_turno(t)
        return jsonify({"status": "enviado"}), 202
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@email_bp.route("/send/confirmacion/<int:id_turno>", methods=["POST"])
def send_confirmacion(id_turno: int):
    svc = TurnoService()
    t = svc.get_by_id(id_turno)
    if not t:
        return jsonify({"error": "turno no encontrado"}), 404
    email_svc = current_app.extensions.get("email_service")
    if not email_svc:
        return jsonify({"error": "Email service no inicializado"}), 500
    try:
        email_svc.send_confirmacion(t)
        return jsonify({"status": "enviado"}), 202
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@email_bp.route("/send/reprogramacion/<int:id_turno>", methods=["POST"])
def send_reprogramacion(id_turno: int):
    svc = TurnoService()
    t = svc.get_by_id(id_turno)
    if not t:
        return jsonify({"error": "turno no encontrado"}), 404
    email_svc = current_app.extensions.get("email_service")
    if not email_svc:
        return jsonify({"error": "Email service no inicializado"}), 500
    try:
        email_svc.send_reprogramacion(t)
        return jsonify({"status": "enviado"}), 202
    except Exception as e:
        return jsonify({"error": str(e)}), 500
