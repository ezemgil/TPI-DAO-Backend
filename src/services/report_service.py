from typing import Optional, Any, Dict
from src.reports import ReportService as ReportsImpl


class ReportService:
    def __init__(self):
        self._impl = ReportsImpl()

    def turnos_por_medico(self, fecha_desde: str, fecha_hasta: str, id_medico: Optional[int] = None, fmt: str = "json") -> Any:
        return self._impl.turnos_por_medico(fecha_desde, fecha_hasta, id_medico, fmt=fmt)

    def turnos_por_especialidad(self, fecha_desde: str, fecha_hasta: str, fmt: str = "json") -> Any:
        return self._impl.turnos_por_especialidad(fecha_desde, fecha_hasta, fmt=fmt)

    def pacientes_atendidos(self, fecha_desde: str, fecha_hasta: str, fmt: str = "json") -> Any:
        return self._impl.pacientes_atendidos(fecha_desde, fecha_hasta, fmt=fmt)

    def asistencia_stats(self, fecha_desde: str, fecha_hasta: str, chart: bool = False) -> Dict[str, Any]:
        return self._impl.asistencia_stats(fecha_desde, fecha_hasta, chart=chart)

    def list_turnos_por_medico(self, fecha_desde: str, fecha_hasta: str, id_medico: Optional[int] = None, fmt: str = "json") -> Any:
        return self._impl.list_turnos_por_medico(fecha_desde, fecha_hasta, id_medico, fmt=fmt)
