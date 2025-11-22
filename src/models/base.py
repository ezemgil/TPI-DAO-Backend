from dataclasses import asdict, dataclass, field
from typing import Any, Dict


@dataclass
class BaseModel:
    def to_dict(self) -> Dict[str, Any]:
        data = asdict(self)
        return {k: v for k, v in data.items() if v is not None}
