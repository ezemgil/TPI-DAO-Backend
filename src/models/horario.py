from dataclasses import dataclass
from typing import Optional

from .base import BaseModel


@dataclass
class Horario(BaseModel):
    id_horario: Optional[int] = None
    dia_semana: str = ""
    hora_desde: str = ""
    hora_hasta: str = ""
