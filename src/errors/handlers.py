from flask import jsonify
from werkzeug.exceptions import HTTPException

from .exceptions import ConflictError, ValidationError


def register_error_handlers(app):

    @app.errorhandler(ValidationError)
    def _handle_validation_error(err):
        return jsonify({"error": str(err)}), 400

    @app.errorhandler(ConflictError)
    def _handle_conflict_error(err):
        return jsonify({"error": str(err)}), 409

    @app.errorhandler(HTTPException)
    def _handle_http_exception(err):
        if getattr(err, "code", None) == 404:
            return jsonify({"error": "ruta no encontrada"}), 404
        desc = err.description if hasattr(err, "description") else str(err)
        return jsonify({"error": desc}), getattr(err, "code", 500)

    @app.errorhandler(Exception)
    def _handle_generic_error(err):
        return jsonify({"error": "error interno"}), 500


__all__ = ["register_error_handlers"]
