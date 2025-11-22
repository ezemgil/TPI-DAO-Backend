from dataclasses import dataclass
from typing import Optional

from .base import BaseModel


@dataclass
class Receta(BaseModel):
    id_receta: Optional[int] = None
    id_paciente: int = 0
    id_medico: int = 0
    id_turno: int = 0
    detalle: Optional[str] = None
