import os
import sys
from flask import Flask
from flask_cors import CORS

HERE = os.path.abspath(os.path.dirname(__file__))
PROJECT_ROOT = HERE
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from src.routes import register_routes
from src import config
from src.services.email_service import EmailService
try:
    from src.errors.handlers import register_error_handlers
except Exception:
    register_error_handlers = None

try:
    from flask_swagger_ui import get_swaggerui_blueprint
except Exception:
    get_swaggerui_blueprint = None

def create_app() -> Flask:
    app = Flask(__name__)
    app.config["SECRET_KEY"] = config.SECRET_KEY
    
    app.url_map.strict_slashes = False
    
    CORS(app, resources={
        r"/api/*": {
            "origins": config.CORS_ORIGINS,
            "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
            "allow_headers": ["Content-Type", "Authorization"]
        }
    })
    
    try:
        if config.SMTP_HOST and config.SMTP_USER:
            EmailService.init_app(app)
    except Exception:
        import logging

        logging.getLogger(__name__).exception("Mailer no pudo inicializarse")
    register_routes(app)
    if register_error_handlers:
        register_error_handlers(app)

    if get_swaggerui_blueprint is not None:
        import time
        SWAGGER_URL = "/docs"
        API_URL = f"/spec/openapi.yaml?ts={int(time.time())}"
        swaggerui_blueprint = get_swaggerui_blueprint(SWAGGER_URL, API_URL, config={
            "app_name": "TPI DAO Backend API"
        })
        app.register_blueprint(swaggerui_blueprint, url_prefix=SWAGGER_URL)

        from flask import redirect

        def _redirect_to_docs():
            return redirect(SWAGGER_URL)

        app.add_url_rule("/api/v1/docs", endpoint="api_docs_redirect", view_func=_redirect_to_docs)
        app.add_url_rule("/api/v1/docs/", endpoint="api_docs_redirect_slash", view_func=_redirect_to_docs)

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(host=config.HOST, port=config.PORT, debug=config.DEBUG)
