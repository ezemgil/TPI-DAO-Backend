from typing import List, Dict, Any, Optional
from src.reports.strategies import JSONStrategy, CSVStrategy, PDFStrategy


_json_strategy = JSONStrategy()
_csv_strategy = CSVStrategy()
_pdf_strategy = PDFStrategy()


def to_json(rows: List[Dict[str, Any]]) -> str:
    return _json_strategy.export(rows)


def to_csv(rows: List[Dict[str, Any]], header_map: Optional[Dict[str, str]] = None) -> str:
    return _csv_strategy.export(rows, header_map=header_map)


def to_pdf(title: str, rows: List[Dict[str, Any]], chart_bytes: Optional[bytes] = None, header_map: Optional[Dict[str, str]] = None) -> bytes:
    return _pdf_strategy.export(title, rows, chart_bytes=chart_bytes, header_map=header_map)
