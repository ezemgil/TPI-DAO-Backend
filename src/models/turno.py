from dataclasses import dataclass
from typing import Optional

from .base import BaseModel
from .states import get_state


@dataclass
class Turno(BaseModel):
    id_turno: Optional[int] = None
    id_paciente: int = 0
    id_medico: int = 0
    id_especialidad: int = 0
    id_estado_turno: int = 0
    fecha: str = ""
    hora: str = ""
    observaciones: Optional[str] = None
    estado: Optional[dict] = None

    def get_state(self):
        if not self.estado:
            return None
        nombre = self.estado.get("nombre")
        return get_state(nombre)
