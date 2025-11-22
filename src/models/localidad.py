from dataclasses import dataclass
from typing import Optional

from .base import BaseModel


@dataclass
class Localidad(BaseModel):
    id_localidad: Optional[int] = None
    nombre: str = ""
    id_provincia: int = 0
