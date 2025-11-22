from typing import Any, Dict, List, Optional

from ..repositories.historia_clinica_repository import HistoriaClinicaRepository
from .base_service import BaseService


class HistoriaClinicaService(BaseService):
    def __init__(self):
        self.repo = HistoriaClinicaRepository()

    def get_by_id(self, id_value: Any, id_paciente: int = None) -> Optional[Dict[str, Any]]:
        return self.repo.get_by_id(id_value, id_paciente=id_paciente)

    def get_all(self, page: int = 1, per_page: int = 10, id_paciente: int = None) -> Dict[str, Any]:
        return self.repo.get_all(page, per_page, id_paciente=id_paciente)

    def create(self, data: Dict[str, Any]) -> Any:
        return self.repo.create(data)

    def update(self, id_value: Any, data: Dict[str, Any]) -> int:
        return self.repo.update(id_value, data)

    def delete(self, id_value: Any) -> int:
        return self.repo.delete(id_value)
