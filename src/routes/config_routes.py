from flask import Blueprint, jsonify
from src import config

config_bp = Blueprint("config_bp", __name__)


@config_bp.route("/", methods=["GET"])
def get_config():
    return jsonify({
        "duracion_turno_minutos": config.DURACION_TURNO_MINUTOS,
        "anticipacion_turno_horas": config.ANTICIPACION_TURNO_HORAS,
    })
