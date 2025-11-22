from dataclasses import dataclass
from typing import Optional

from .base import BaseModel


@dataclass
class Especialidad(BaseModel):
    id_especialidad: Optional[int] = None
    nombre: str = ""
