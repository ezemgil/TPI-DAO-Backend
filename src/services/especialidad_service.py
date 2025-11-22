from typing import Any, Dict, List, Optional

from ..repositories.especialidad_repository import EspecialidadRepository
from .base_service import BaseService


class EspecialidadService(BaseService):
    def __init__(self):
        self.repo = EspecialidadRepository()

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
