from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional


class BaseRepository(ABC):
    @property
    @abstractmethod
    def table(self) -> str:
        """Nombre de la tabla o entidad gestionada."""

    @property
    @abstractmethod
    def id_column(self) -> str:
        """Nombre de la columna PK para esta entidad."""

    @abstractmethod
    def get_by_id(self, id_value: Any) -> Optional[Dict[str, Any]]:
        raise NotImplementedError()

    @abstractmethod
    def get_all(self, page: int = 1, per_page: int = 10) -> List[Dict[str, Any]]:
        raise NotImplementedError()

    @abstractmethod
    def create(self, data: Dict[str, Any]) -> Any:
        raise NotImplementedError()

    @abstractmethod
    def update(self, id_value: Any, data: Dict[str, Any]) -> int:
        raise NotImplementedError()

    @abstractmethod
    def delete(self, id_value: Any) -> int:
        raise NotImplementedError()
