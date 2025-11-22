from typing import Any, Dict, List, Optional
import datetime

from ..repositories.paciente_repository import PacienteRepository
from .base_service import BaseService
from src.errors import ConflictError, ValidationError
from src.utils.validators import is_valid_dni
import re


class PacienteService(BaseService):
    def __init__(self):
        self.repo = PacienteRepository()

    def get_by_id(self, id_value: Any) -> Optional[Dict[str, Any]]:
        return self.repo.get_by_id(id_value)

    def get_all(self, page: int = 1, per_page: int = 10, filters: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        return self.repo.get_all(page, per_page, filters=filters)

    def count(self, filters: Dict[str, Any] = None) -> int:
        return self.repo.count(filters=filters)

    def create(self, data: Dict[str, Any]) -> Any:
        if not isinstance(data, dict):
            raise ValidationError("el payload debe ser un objeto JSON")

        required = ["nro_documento", "nombre", "apellido", "id_tipo_documento", "id_localidad"]
        for r in required:
            if r not in data or (isinstance(data.get(r), str) and not data.get(r).strip()):
                raise ValidationError(f"{r} es obligatorio")

        nro = str(data.get("nro_documento")).strip()
        if not is_valid_dni(nro):
            raise ValidationError("nro_documento inválido o no plausible")

        id_tipo = int(data.get("id_tipo_documento"))
        existing = self.repo.find_by_documento_and_tipo(nro, id_tipo)
        if existing:
            raise ConflictError("Ya existe un paciente con ese nro_documento y tipo")

        email = data.get("email")
        if email:
            if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
                raise ValidationError("email con formato inválido")

        fecha_nacimiento = data.get("fecha_nacimiento")
        if fecha_nacimiento:
            try:
                fecha_nac = datetime.date.fromisoformat(fecha_nacimiento)
                hoy = datetime.date.today()
                if fecha_nac > hoy:
                    raise ValidationError("La fecha de nacimiento no puede ser posterior a la fecha actual")
            except ValueError:
                raise ValidationError("Formato de fecha de nacimiento inválido (debe ser YYYY-MM-DD)")

        return self.repo.create(data)

    def update(self, id_value: Any, data: Dict[str, Any]) -> int:
        nro = data.get("nro_documento")
        id_tipo = data.get("id_tipo_documento")
        if nro is not None or id_tipo is not None:
            current = self.repo.get_by_id(id_value)
            if current is None:
                raise ValidationError("Paciente no encontrado")
            nro_check = str(nro if nro is not None else current.get("nro_documento")).strip()
            id_tipo_check = int(id_tipo if id_tipo is not None else current.get("id_tipo_documento"))
            found = self.repo.find_by_documento_and_tipo(nro_check, id_tipo_check)
            if found and not (len(found) == 1 and found[0].get("id_paciente") == id_value):
                raise ConflictError("Ya existe otro paciente con ese nro_documento y tipo")
        
        fecha_nacimiento = data.get("fecha_nacimiento")
        if fecha_nacimiento:
            try:
                fecha_nac = datetime.date.fromisoformat(fecha_nacimiento)
                hoy = datetime.date.today()
                if fecha_nac > hoy:
                    raise ValidationError("La fecha de nacimiento no puede ser posterior a la fecha actual")
            except ValueError:
                raise ValidationError("Formato de fecha de nacimiento inválido (debe ser YYYY-MM-DD)")
        
        return self.repo.update(id_value, data)

    def delete(self, id_value: Any) -> int:
        return self.repo.delete(id_value)
