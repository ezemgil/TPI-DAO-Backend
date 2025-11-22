from dataclasses import dataclass
from typing import Optional

from .base import BaseModel


@dataclass
class Medico(BaseModel):
    id_medico: Optional[int] = None
    id_tipo_documento: int = 0
    nro_documento: str = ""
    nombre: str = ""
    apellido: str = ""
    telefono: Optional[str] = None
    email: Optional[str] = None
    img_url: Optional[str] = None
    matricula: str = ""
    biografia: Optional[str] = None
    id_localidad: int = 0
