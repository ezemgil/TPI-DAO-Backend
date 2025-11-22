from dataclasses import dataclass
from typing import Optional

from .base import BaseModel


@dataclass
class Provincia(BaseModel):
    id_provincia: Optional[int] = None
    nombre: str = ""
