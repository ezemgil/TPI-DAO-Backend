from flask import Flask

from .paciente_routes import paciente_bp
from .medico_routes import medico_bp
from .especialidad_routes import especialidad_bp
from .horario_routes import horario_bp
from .turno_routes import turno_bp
from .historia_clinica_routes import historia_clinica_bp
from .receta_routes import receta_bp
from .report_routes import report_bp
from .localidad_routes import localidad_bp
from .provincia_routes import provincia_bp
from .tipo_documento_routes import tipo_documento_bp
from .docs_routes import docs_bp
from .email_routes import email_bp
from .config_routes import config_bp
from .. import config


def register_routes(app: Flask) -> None:
    API_PREFIX = config.API_PREFIX
    app.register_blueprint(paciente_bp, url_prefix=f"{API_PREFIX}/pacientes")
    app.register_blueprint(medico_bp, url_prefix=f"{API_PREFIX}/medicos")
    app.register_blueprint(especialidad_bp, url_prefix=f"{API_PREFIX}/especialidades")
    app.register_blueprint(horario_bp, url_prefix=f"{API_PREFIX}/horarios")
    app.register_blueprint(turno_bp, url_prefix=f"{API_PREFIX}/turnos")
    app.register_blueprint(historia_clinica_bp, url_prefix=f"{API_PREFIX}/historias_clinicas")
    app.register_blueprint(receta_bp, url_prefix=f"{API_PREFIX}/recetas")
    app.register_blueprint(report_bp, url_prefix=f"{API_PREFIX}/reports")
    app.register_blueprint(localidad_bp, url_prefix=f"{API_PREFIX}/localidades")
    app.register_blueprint(provincia_bp, url_prefix=f"{API_PREFIX}/provincias")
    app.register_blueprint(tipo_documento_bp, url_prefix=f"{API_PREFIX}/tipos_documento")
    app.register_blueprint(email_bp, url_prefix=f"{API_PREFIX}/emails")
    app.register_blueprint(config_bp, url_prefix=f"{API_PREFIX}/config")
    app.register_blueprint(docs_bp, url_prefix="/spec")
