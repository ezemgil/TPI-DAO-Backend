from .pendiente import PendienteState
from .confirmado import ConfirmadoState
from .cancelado import CanceladoState
from .ausente import AusenteState
from .completado import CompletadoState
from .reprogramado import ReprogramadoState
from .atendido import AtendidoState

_REGISTRY = {
    "Pendiente": PendienteState(),
    "Confirmado": ConfirmadoState(),
    "Cancelado": CanceladoState(),
    "Ausente": AusenteState(),
    "Completado": CompletadoState(),
    "Reprogramado": ReprogramadoState(),
    "Atendido": AtendidoState(),
}


def get_state(name: str):
    s = _REGISTRY.get(name)
    if not s:
        raise ValueError(f"Estado desconocido de turno: {name}")
    return s

__all__ = ["get_state"]
