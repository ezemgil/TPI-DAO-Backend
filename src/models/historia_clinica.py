from dataclasses import dataclass
from typing import Optional

from .base import BaseModel


@dataclass
class HistoriaClinica(BaseModel):
    id_historia_clinica: Optional[int] = None
    id_paciente: int = 0
    fecha: str = ""
    observaciones: Optional[str] = None
