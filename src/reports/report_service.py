from typing import Optional, List, Dict, Any
from . import exporters
from .queries import ReportQueries
from io import BytesIO


class ReportService:
    def __init__(self):
        self.queries = ReportQueries()

    def turnos_por_medico(self, fecha_desde: str, fecha_hasta: str, id_medico: Optional[int] = None, fmt: str = "json") -> Any:
        rows = self.queries.turnos_por_medico(fecha_desde, fecha_hasta, id_medico)
        if fmt == "json":
            return exporters.to_json(rows)
        if fmt == "csv":
            header_map = {"id_medico": "ID Médico", "medico": "Médico", "fecha": "Fecha", "turnos_count": "Cantidad de turnos"}
            return exporters.to_csv(rows, header_map=header_map)
        if fmt == "pdf":
            header_map = {"id_medico": "ID Médico", "medico": "Médico", "fecha": "Fecha", "turnos_count": "Cantidad de turnos"}
            return exporters.to_pdf("Turnos por médico", rows, header_map=header_map)
        raise ValueError("format no soportado")

    def list_turnos_por_medico(self, fecha_desde: str, fecha_hasta: str, id_medico: Optional[int] = None, fmt: str = "json") -> Any:
        rows = self.queries.list_turnos_por_medico(fecha_desde, fecha_hasta, id_medico)
        def _to_nested(r: Dict[str, Any]) -> Dict[str, Any]:
            return {
                "turno_id": r.get("id_turno"),
                "fecha": r.get("fecha"),
                "hora": r.get("hora"),
                "estado": r.get("estado"),
                "paciente": {
                    "id": r.get("paciente_id"),
                    "nombre": r.get("paciente_nombre"),
                    "apellido": r.get("paciente_apellido"),
                    "nro_documento": r.get("paciente_nro_documento"),
                    "email": r.get("paciente_email"),
                },
                "medico": {
                    "id": r.get("medico_id"),
                    "nombre": r.get("medico_nombre"),
                    "apellido": r.get("medico_apellido"),
                    "matricula": r.get("medico_matricula"),
                    "img_url": r.get("medico_img_url"),
                },
            }

        if fmt == "json":
            nested = [_to_nested(r) for r in rows]
            return exporters.to_json(nested)
        if fmt == "csv":
            header_map = {
                "turno_id": "ID Turno",
                "paciente_id": "ID Paciente",
                "medico_id": "ID Médico",
                "id_estado_turno": "ID Estado",
                "fecha": "Fecha",
                "hora": "Hora",
                "paciente_nombre": "Paciente",
                "medico_nombre": "Médico",
                "estado": "Estado",
            }
            flat_rows = []
            for r in rows:
                flat_rows.append({
                    "turno_id": r.get("id_turno"),
                    "paciente_id": r.get("paciente_id"),
                    "medico_id": r.get("medico_id"),
                    "id_estado_turno": r.get("id_estado_turno"),
                    "fecha": r.get("fecha"),
                    "hora": r.get("hora"),
                    "paciente_nombre": f"{r.get('paciente_nombre','')} {r.get('paciente_apellido','')}",
                    "medico_nombre": f"{r.get('medico_nombre','')} {r.get('medico_apellido','')}",
                    "estado": r.get("estado"),
                })
            return exporters.to_csv(flat_rows, header_map=header_map)
        if fmt == "pdf":
            header_map = {
                "turno_id": "ID Turno",
                "paciente_nombre": "Paciente",
                "medico_nombre": "Médico",
                "fecha": "Fecha",
                "hora": "Hora",
                "estado": "Estado",
            }
            flat_rows = []
            for r in rows:
                flat_rows.append({
                    "turno_id": r.get("id_turno"),
                    "paciente_nombre": f"{r.get('paciente_nombre','')} {r.get('paciente_apellido','')}",
                    "medico_nombre": f"{r.get('medico_nombre','')} {r.get('medico_apellido','')}",
                    "fecha": r.get("fecha"),
                    "hora": r.get("hora"),
                    "estado": r.get("estado"),
                })
            return exporters.to_pdf("Listado de turnos por médico", flat_rows, header_map=header_map)
        raise ValueError("format no soportado")

    def turnos_por_especialidad(self, fecha_desde: str, fecha_hasta: str, fmt: str = "json") -> Any:
        rows = self.queries.turnos_por_especialidad(fecha_desde, fecha_hasta)
        if fmt == "json":
            return exporters.to_json(rows)
        if fmt == "csv":
            header_map = {"id_especialidad": "ID Especialidad", "especialidad": "Especialidad", "turnos_count": "Cantidad de turnos"}
            return exporters.to_csv(rows, header_map=header_map)
        if fmt == "pdf":
            header_map = {"id_especialidad": "ID Especialidad", "especialidad": "Especialidad", "turnos_count": "Cantidad de turnos"}
            return exporters.to_pdf("Turnos por especialidad", rows, header_map=header_map)
        raise ValueError("format no soportado")

    def pacientes_atendidos(self, fecha_desde: str, fecha_hasta: str, fmt: str = "json") -> Any:
        rows = self.queries.pacientes_atendidos(fecha_desde, fecha_hasta)
        if fmt == "json":
            return exporters.to_json(rows)
        if fmt == "csv":
            header_map = {"id_paciente": "ID Paciente", "paciente": "Paciente", "nro_documento": "Nro Documento"}
            return exporters.to_csv(rows, header_map=header_map)
        if fmt == "pdf":
            header_map = {"id_paciente": "ID Paciente", "paciente": "Paciente", "nro_documento": "Nro Documento", "fecha_atencion": "Fecha"}
            return exporters.to_pdf("Pacientes atendidos", rows, header_map=header_map)
        raise ValueError("format no soportado")

    def asistencia_stats(self, fecha_desde: str, fecha_hasta: str, chart: bool = False) -> Dict[str, Any]:
        rows = self.queries.asistencia_stats(fecha_desde, fecha_hasta)
        total = sum(r.get("cnt", 0) for r in rows)
        res = {r.get("estado"): r.get("cnt") for r in rows}
        if chart:
            try:
                import matplotlib.pyplot as plt
                buf = BytesIO()
                labels = list(res.keys())
                sizes = list(res.values())
                plt.figure(figsize=(4, 4))
                plt.pie(sizes, labels=labels, autopct="%1.1f%%")
                plt.axis("equal")
                plt.tight_layout()
                plt.savefig(buf, format="png")
                buf.seek(0)
                chart_bytes = buf.getvalue()
                plt.close()
                res["chart_png"] = chart_bytes
            except Exception:
                res["chart_png"] = None
        res["total"] = total
        return res
