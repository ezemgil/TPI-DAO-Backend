from typing import List, Dict, Any, Optional
import csv
import io


class CSVStrategy:
    def export(self, rows: List[Dict[str, Any]], header_map: Optional[Dict[str, str]] = None, **kwargs) -> str:
        if not rows:
            return ""
        output = io.StringIO()
        writer = csv.writer(output)
        keys = list(rows[0].keys())
        if header_map:
            header = [header_map.get(k, k) for k in keys]
        else:
            header = keys
        writer.writerow(header)
        for r in rows:
            writer.writerow([r.get(k, "") for k in keys])
        return output.getvalue()
