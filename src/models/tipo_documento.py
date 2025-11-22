from dataclasses import dataclass
from typing import Optional

from .base import BaseModel


@dataclass
class TipoDocumento(BaseModel):
    id_tipo_documento: Optional[int] = None
    nombre: str = ""
