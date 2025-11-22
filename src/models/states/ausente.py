from __future__ import annotations
from src.models.states.base_state import BaseTurnoState


class AusenteState(BaseTurnoState):
    def __init__(self):
        super().__init__("Ausente", [])
