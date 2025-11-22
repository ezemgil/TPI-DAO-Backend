from .provincia_repository import ProvinciaRepository
from .localidad_repository import LocalidadRepository
from .tipo_documento_repository import TipoDocumentoRepository
from .paciente_repository import PacienteRepository
from .medico_repository import MedicoRepository
from .especialidad_repository import EspecialidadRepository
from .medicos_especialidades_repository import MedicosEspecialidadesRepository
from .horario_repository import HorarioRepository
from .horarios_medicos_repository import HorariosMedicosRepository
from .estado_turno_repository import EstadoTurnoRepository
from .turno_repository import TurnoRepository
from .historia_clinica_repository import HistoriaClinicaRepository
from .receta_repository import RecetaRepository

__all__ = [
    "ProvinciaRepository",
    "LocalidadRepository",
    "TipoDocumentoRepository",
    "PacienteRepository",
    "MedicoRepository",
    "EspecialidadRepository",
    "MedicosEspecialidadesRepository",
    "HorarioRepository",
    "HorariosMedicosRepository",
    "EstadoTurnoRepository",
    "TurnoRepository",
    "HistoriaClinicaRepository",
    "RecetaRepository",
]
