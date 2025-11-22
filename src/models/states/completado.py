from __future__ import annotations
from src.models.states.base_state import BaseTurnoState


class CompletadoState(BaseTurnoState):
    def __init__(self):
        super().__init__("Completado", [])