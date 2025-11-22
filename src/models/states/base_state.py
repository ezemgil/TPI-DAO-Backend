from __future__ import annotations
from typing import List


class BaseTurnoState:
    name: str
    allowed: List[str]

    def __init__(self, name: str, allowed: List[str]):
        self.name = name
        self.allowed = allowed

    def can_transition_to(self, target: str) -> bool:
        return target in self.allowed
