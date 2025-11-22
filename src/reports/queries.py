from typing import List, Dict, Any, Optional
from ..db.connection import get_connection


class ReportQueries:
    def __init__(self, conn=None):
        self.conn = conn or get_connection()

    def turnos_por_medico(self, fecha_desde: str, fecha_hasta: str, id_medico: Optional[int] = None) -> List[Dict[str, Any]]:
        sql = """
        SELECT
          t.id_medico,
          m.nombre || ' ' || m.apellido AS medico,
          t.fecha,
          COUNT(1) AS turnos_count
        FROM turnos t
        JOIN medicos m ON m.id_medico = t.id_medico
        WHERE t.fecha BETWEEN ? AND ?
          """
        params: List[Any] = [fecha_desde, fecha_hasta]
        if id_medico is not None:
            sql += " AND t.id_medico = ?"
            params.append(id_medico)
        sql += " GROUP BY t.id_medico, t.fecha ORDER BY t.id_medico, t.fecha"
        cur = self.conn.execute(sql, tuple(params))
        return [dict(r) for r in cur.fetchall()]

    def list_turnos_por_medico(self, fecha_desde: str, fecha_hasta: str, id_medico: Optional[int] = None) -> List[Dict[str, Any]]:
        sql = """
        SELECT
          t.id_turno,
          t.fecha,
          t.hora,
          t.id_estado_turno,
          e.nombre AS estado,

          p.id_paciente AS paciente_id,
          p.nombre AS paciente_nombre,
          p.apellido AS paciente_apellido,
          p.nro_documento AS paciente_nro_documento,
          p.email AS paciente_email,

          m.id_medico AS medico_id,
          m.nombre AS medico_nombre,
          m.apellido AS medico_apellido,
          m.matricula AS medico_matricula,
          m.img_url AS medico_img_url
        FROM turnos t
        JOIN pacientes p ON p.id_paciente = t.id_paciente
        JOIN medicos m ON m.id_medico = t.id_medico
        JOIN estados_turno e ON e.id_estado_turno = t.id_estado_turno
        WHERE t.fecha BETWEEN ? AND ?
        """
        params: List[Any] = [fecha_desde, fecha_hasta]
        if id_medico is not None:
            sql += " AND t.id_medico = ?"
            params.append(id_medico)
        sql += " ORDER BY t.fecha, t.hora"
        cur = self.conn.execute(sql, tuple(params))
        return [dict(r) for r in cur.fetchall()]

    def turnos_por_especialidad(self, fecha_desde: str, fecha_hasta: str) -> List[Dict[str, Any]]:
        sql = """
        SELECT esp.id_especialidad, esp.nombre AS especialidad, COUNT(1) AS turnos_count
        FROM turnos t
        JOIN especialidades esp ON esp.id_especialidad = t.id_especialidad
        WHERE t.fecha BETWEEN ? AND ?
        GROUP BY esp.id_especialidad, esp.nombre
        ORDER BY turnos_count DESC
        """
        cur = self.conn.execute(sql, (fecha_desde, fecha_hasta))
        return [dict(r) for r in cur.fetchall()]

    def pacientes_atendidos(self, fecha_desde: str, fecha_hasta: str) -> List[Dict[str, Any]]:
        sql = """
        SELECT DISTINCT p.id_paciente, p.nombre || ' ' || p.apellido AS paciente, p.nro_documento
        FROM turnos t
        JOIN pacientes p ON p.id_paciente = t.id_paciente
        JOIN estados_turno e ON e.id_estado_turno = t.id_estado_turno
        WHERE t.fecha BETWEEN ? AND ?
        AND e.nombre = 'Atendido'
        ORDER BY p.apellido, p.nombre
        """
        cur = self.conn.execute(sql, (fecha_desde, fecha_hasta))
        return [dict(r) for r in cur.fetchall()]

    def asistencia_stats(self, fecha_desde: str, fecha_hasta: str) -> List[Dict[str, Any]]:
        """Return counts grouped by estado (asistencia vs no asistencia determined by estado nombre)."""
        sql = """
        SELECT e.nombre AS estado, COUNT(1) AS cnt
        FROM turnos t
        JOIN estados_turno e ON e.id_estado_turno = t.id_estado_turno
        WHERE t.fecha BETWEEN ? AND ?
        GROUP BY e.nombre
        """
        cur = self.conn.execute(sql, (fecha_desde, fecha_hasta))
        return [dict(r) for r in cur.fetchall()]


_default = ReportQueries()

def turnos_por_medico(fecha_desde: str, fecha_hasta: str, id_medico: Optional[int] = None):
    return _default.turnos_por_medico(fecha_desde, fecha_hasta, id_medico)


def list_turnos_por_medico(fecha_desde: str, fecha_hasta: str, id_medico: Optional[int] = None):
    return _default.list_turnos_por_medico(fecha_desde, fecha_hasta, id_medico)


def turnos_por_especialidad(fecha_desde: str, fecha_hasta: str):
    return _default.turnos_por_especialidad(fecha_desde, fecha_hasta)


def pacientes_atendidos(fecha_desde: str, fecha_hasta: str):
    return _default.pacientes_atendidos(fecha_desde, fecha_hasta)


def asistencia_stats(fecha_desde: str, fecha_hasta: str):
    return _default.asistencia_stats(fecha_desde, fecha_hasta)
