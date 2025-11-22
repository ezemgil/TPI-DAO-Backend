"""Modelos de dominio para persistencia.

Este paquete define dataclasses que representan las entidades del esquema
de la base de datos. Cada entidad tiene su propio módulo; aquí se re-exportan
para facilitar la importación.
"""

from .provincia import Provincia
from .localidad import Localidad
from .tipo_documento import TipoDocumento
from .paciente import Paciente
from .medico import Medico
from .especialidad import Especialidad
from .horario import Horario
from .estado_turno import EstadoTurno
from .turno import Turno
from .historia_clinica import HistoriaClinica
from .receta import Receta

__all__ = [
    "Provincia",
    "Localidad",
    "TipoDocumento",
    "Paciente",
    "Medico",
    "Especialidad",
    "Horario",
    "EstadoTurno",
    "Turno",
    "HistoriaClinica",
    "Receta",
]
