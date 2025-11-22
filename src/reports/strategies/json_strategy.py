from typing import List, Dict, Any
import json


class JSONStrategy:
    def export(self, rows: List[Dict[str, Any]], **kwargs) -> str:
        return json.dumps(rows, ensure_ascii=False, default=str)
