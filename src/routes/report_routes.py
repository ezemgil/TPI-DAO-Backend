from flask import Blueprint, request, Response, jsonify
import base64
from src.services.report_service import ReportService

report_bp = Blueprint("reports", __name__)
_svc = ReportService()


@report_bp.route("/turnos_por_medico", methods=["GET"])
def get_turnos_por_medico():
    fecha_desde = request.args.get("fecha_desde")
    fecha_hasta = request.args.get("fecha_hasta")
    id_medico = request.args.get("id_medico")
    fmt = request.args.get("format", "json")
    if not fecha_desde or not fecha_hasta:
        return jsonify({"error": "fecha_desde y fecha_hasta son obligatorios"}), 400
    try:
        id_medico_val = int(id_medico) if id_medico else None
        data = _svc.turnos_por_medico(fecha_desde, fecha_hasta, id_medico_val, fmt=fmt)
        if fmt == "json":
            return Response(data, mimetype="application/json; charset=utf-8")
        if fmt == "csv":
            return Response(data, mimetype="text/csv")
        if fmt == "pdf":
            return Response(data, mimetype="application/pdf")
        return jsonify({"error": "format no soportado"}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@report_bp.route("/turnos_por_especialidad", methods=["GET"])
def get_turnos_por_especialidad():
    fecha_desde = request.args.get("fecha_desde")
    fecha_hasta = request.args.get("fecha_hasta")
    fmt = request.args.get("format", "json")
    if not fecha_desde or not fecha_hasta:
        return jsonify({"error": "fecha_desde y fecha_hasta son obligatorios"}), 400
    try:
        data = _svc.turnos_por_especialidad(fecha_desde, fecha_hasta, fmt=fmt)
        if fmt == "json":
            return Response(data, mimetype="application/json; charset=utf-8")
        if fmt == "csv":
            return Response(data, mimetype="text/csv")
        if fmt == "pdf":
            return Response(data, mimetype="application/pdf")
        return jsonify({"error": "format no soportado"}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@report_bp.route("/pacientes_atendidos", methods=["GET"])
def get_pacientes_atendidos():
    fecha_desde = request.args.get("fecha_desde")
    fecha_hasta = request.args.get("fecha_hasta")
    fmt = request.args.get("format", "json")
    if not fecha_desde or not fecha_hasta:
        return jsonify({"error": "fecha_desde y fecha_hasta son obligatorios"}), 400
    try:
        data = _svc.pacientes_atendidos(fecha_desde, fecha_hasta, fmt=fmt)
        if fmt == "json":
            return Response(data, mimetype="application/json; charset=utf-8")
        if fmt == "csv":
            return Response(data, mimetype="text/csv")
        if fmt == "pdf":
            return Response(data, mimetype="application/pdf")
        return jsonify({"error": "format no soportado"}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@report_bp.route("/asistencia_stats", methods=["GET"])
def get_asistencia_stats():
    fecha_desde = request.args.get("fecha_desde")
    fecha_hasta = request.args.get("fecha_hasta")
    fmt = request.args.get("format", "json")
    chart = request.args.get("chart", "false").lower() in ("1", "true", "yes")
    if not fecha_desde or not fecha_hasta:
        return jsonify({"error": "fecha_desde y fecha_hasta son obligatorios"}), 400
    try:
        res = _svc.asistencia_stats(fecha_desde, fecha_hasta, chart=chart)
        chart_bytes = res.get("chart_png") if chart else None
        rows = []
        for k, v in res.items():
            if k == "chart_png" or k == "total":
                continue
            rows.append({"estado": k, "cnt": v})
        if fmt == "json":
            out = dict(res)
            if chart_bytes:
                out["chart_png"] = base64.b64encode(chart_bytes).decode("ascii")
            return jsonify(out)

        if fmt == "csv":
            header_map = {"estado": "Estado", "cnt": "Cantidad"}
            csv_data = _svc._to_csv_helper(rows, header_map) if hasattr(_svc, "_to_csv_helper") else None
            if csv_data is None:
                from src.reports import exporters
                csv_data = exporters.to_csv(rows, header_map=header_map)
            return Response(csv_data, mimetype="text/csv")

        if fmt == "pdf":
            from src.reports import exporters
            pdf = exporters.to_pdf("Asistencia vs Inasistencia", rows, chart_bytes=chart_bytes)
            return Response(pdf, mimetype="application/pdf")

        return jsonify({"error": "format no soportado"}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@report_bp.route("/list_turnos_por_medico", methods=["GET"])
def list_turnos_por_medico():
    fecha_desde = request.args.get("fecha_desde")
    fecha_hasta = request.args.get("fecha_hasta")
    id_medico = request.args.get("id_medico")
    fmt = request.args.get("format", "json")
    if not fecha_desde or not fecha_hasta:
        return jsonify({"error": "fecha_desde y fecha_hasta son obligatorios"}), 400
    try:
        id_medico_val = int(id_medico) if id_medico else None
        data = _svc.list_turnos_por_medico(fecha_desde, fecha_hasta, id_medico_val, fmt=fmt)
        if fmt == "json":
            return Response(data, mimetype="application/json; charset=utf-8")
        if fmt == "csv":
            return Response(data, mimetype="text/csv")
        if fmt == "pdf":
            return Response(data, mimetype="application/pdf")
        return jsonify({"error": "format no soportado"}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500
