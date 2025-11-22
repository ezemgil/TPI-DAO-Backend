from typing import Any, Dict, List, Optional

from ..repositories.medico_repository import MedicoRepository
from .base_service import BaseService
from ..repositories.especialidad_repository import EspecialidadRepository
from ..repositories.medicos_especialidades_repository import MedicosEspecialidadesRepository
from ..repositories.horarios_medicos_repository import HorariosMedicosRepository
from ..repositories.horario_repository import HorarioRepository
from ..db.connection import get_connection


class MedicoService(BaseService):
    def __init__(self):
        self.repo = MedicoRepository()
        self._especialidad_repo = EspecialidadRepository()
        self._medico_especialidades_repo = MedicosEspecialidadesRepository()
        self._horario_repo = HorarioRepository()
        self._horarios_medicos_repo = HorariosMedicosRepository()

    def get_by_id(self, id_value: Any) -> Optional[Dict[str, Any]]:
        return self.repo.get_by_id(id_value)

    def get_all(self, page: int = 1, per_page: int = 10) -> List[Dict[str, Any]]:
        return self.repo.get_all(page, per_page)

    def create(self, data: Dict[str, Any]) -> Any:
        return self.repo.create(data)

    def update(self, id_value: Any, data: Dict[str, Any]) -> int:
        return self.repo.update(id_value, data)

    def delete(self, id_value: Any) -> int:
        return self.repo.delete(id_value)

    def assign_specialties(self, medico_id: int, especialidad_ids: list[int]) -> dict:
        medico = self.repo.get_by_id(medico_id)
        if medico is None:
            raise ValueError(f"Medico {medico_id} not found")
        if not especialidad_ids:
            return {"added": [], "ignored": []}
        for e_id in especialidad_ids:
            if self._especialidad_repo.get_by_id(e_id) is None:
                raise ValueError(f"Especialidad {e_id} not found")

        added = self._medico_especialidades_repo.add_many(medico_id, especialidad_ids)
        existing = set(especialidad_ids) - set(added)
        ignored = [e for e in especialidad_ids if e in existing]
        return {"added": added, "ignored": ignored}

    def assign_horarios(self, medico_id: int, horario_ids: list[int]) -> dict:
        medico = self.repo.get_by_id(medico_id)
        if medico is None:
            raise ValueError(f"Medico {medico_id} not found")
        if not horario_ids:
            return {"added": [], "ignored": []}
        for h_id in horario_ids:
            if self._horario_repo.get_by_id(h_id) is None:
                raise ValueError(f"Horario {h_id} not found")

        added = self._horarios_medicos_repo.add_many(medico_id, horario_ids)
        existing = set(horario_ids) - set(added)
        ignored = [h for h in horario_ids if h in existing]
        return {"added": added, "ignored": ignored}

    def remove_specialties(self, medico_id: int, especialidad_ids: list[int]) -> int:
        medico = self.repo.get_by_id(medico_id)
        if medico is None:
            raise ValueError(f"Medico {medico_id} not found")
        if not especialidad_ids:
            return 0
        for e_id in especialidad_ids:
            if self._especialidad_repo.get_by_id(e_id) is None:
                raise ValueError(f"Especialidad {e_id} not found")
        deleted = self._medico_especialidades_repo.remove_many(medico_id, especialidad_ids)
        return deleted

    def remove_horarios(self, medico_id: int, horario_ids: list[int]) -> int:
        medico = self.repo.get_by_id(medico_id)
        if medico is None:
            raise ValueError(f"Medico {medico_id} not found")
        if not horario_ids:
            return 0
        for h_id in horario_ids:
            if self._horario_repo.get_by_id(h_id) is None:
                raise ValueError(f"Horario {h_id} not found")
        deleted = self._horarios_medicos_repo.remove_many(medico_id, horario_ids)
        return deleted
