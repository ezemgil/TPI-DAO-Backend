from __future__ import annotations
from src.models.states.base_state import BaseTurnoState


class PendienteState(BaseTurnoState):
    def __init__(self):
        super().__init__("Pendiente", ["Confirmado", "Cancelado", "Reprogramado"])
