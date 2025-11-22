from dataclasses import dataclass
from typing import Optional

from .base import BaseModel


@dataclass
class Paciente(BaseModel):
    id_paciente: Optional[int] = None
    id_tipo_documento: int = 0
    nro_documento: str = ""
    nombre: str = ""
    apellido: str = ""
    telefono: Optional[str] = None
    email: Optional[str] = None
    calle: Optional[str] = None
    nro_calle: Optional[str] = None
    id_localidad: int = 0
