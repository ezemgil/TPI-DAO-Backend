from flask import Blueprint, send_from_directory
import os

docs_bp = Blueprint("docs_bp", __name__)


@docs_bp.route('/openapi.yaml')
def openapi_yaml():
    base = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
    docs_dir = os.path.join(base, 'docs')
    try:
        return send_from_directory(docs_dir, 'openapi.yaml')
    except Exception as exc:
        print('Error al servir openapi.yaml:', exc)
        raise
