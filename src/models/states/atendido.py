from __future__ import annotations
from src.models.states.base_state import BaseTurnoState


class AtendidoState(BaseTurnoState):
    def __init__(self):
        super().__init__("Atendido", ["Completado", "Cancelado"]) 
