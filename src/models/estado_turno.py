from dataclasses import dataclass
from typing import Optional

from .base import BaseModel


@dataclass
class EstadoTurno(BaseModel):
    id_estado_turno: Optional[int] = None
    nombre: str = ""
