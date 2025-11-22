from typing import Any, Dict, List, Optional


class BaseService:
    def get_by_id(self, id_value: Any) -> Optional[Dict[str, Any]]:
        raise NotImplementedError()

    def get_all(self, page: int = 1, per_page: int = 10) -> List[Dict[str, Any]]:
        raise NotImplementedError()

    def create(self, data: Dict[str, Any]) -> Any:
        raise NotImplementedError()

    def update(self, id_value: Any, data: Dict[str, Any]) -> int:
        raise NotImplementedError()

    def delete(self, id_value: Any) -> int:
        raise NotImplementedError()
