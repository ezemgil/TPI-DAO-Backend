from .provincia_service import ProvinciaService
from .localidad_service import LocalidadService
from .tipo_documento_service import TipoDocumentoService
from .paciente_service import PacienteService
from .medico_service import MedicoService
from .especialidad_service import EspecialidadService
from .turno_service import TurnoService
from .historia_clinica_service import HistoriaClinicaService
from .receta_service import RecetaService

__all__ = [
    "ProvinciaService",
    "LocalidadService",
    "TipoDocumentoService",
    "PacienteService",
    "MedicoService",
    "EspecialidadService",
    "TurnoService",
    "HistoriaClinicaService",
    "RecetaService",
]
