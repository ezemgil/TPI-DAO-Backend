from __future__ import annotations
from src.models.states.base_state import BaseTurnoState


class ConfirmadoState(BaseTurnoState):
    def __init__(self):
        super().__init__("Confirmado", ["Completado", "Ausente", "Cancelado", "Reprogramado", "Atendido"])
