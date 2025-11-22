from typing import List, Dict, Any, Optional
import io
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus.tables import Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.pdfbase.pdfmetrics import stringWidth

from reportlab.lib.colors import HexColor
from reportlab.platypus import KeepTogether
from datetime import datetime

class PDFStrategy:
    def export(self, title: str, rows: List[Dict[str, Any]], chart_bytes: Optional[bytes] = None, header_map: Optional[Dict[str, str]] = None, **kwargs) -> bytes:
        buf = io.BytesIO()
        doc = SimpleDocTemplate(buf, pagesize=letter, leftMargin=36, rightMargin=36, topMargin=110, bottomMargin=54)
        styles = getSampleStyleSheet()
        elems = []

        title_style = ParagraphStyle('report_title', parent=styles['Title'], fontName='Helvetica-Bold', fontSize=16, leading=20, textColor=HexColor('#212529'))
        elems.append(Spacer(1, 6))
        elems.append(Paragraph(title, title_style))
        elems.append(Spacer(1, 8))

        if chart_bytes:
            img_buf = io.BytesIO(chart_bytes)
            elems.append(Image(img_buf, width=5 * inch, height=3.5 * inch))
            elems.append(Spacer(1, 12))

        if rows:
            keys = list(rows[0].keys())
            header_display = [header_map.get(k, k) if header_map else k for k in keys]

            cell_style = ParagraphStyle('cell', fontName='Helvetica', fontSize=9, leading=11, textColor=HexColor('#212529'))
            header_style = ParagraphStyle('header', fontName='Helvetica-Bold', fontSize=10, leading=12, textColor=HexColor('#ffffff'))

            data = [[Paragraph(str(h), header_style) for h in header_display]]
            for r in rows:
                row = []
                for h in keys:
                    val = r.get(h, "")
                    row.append(Paragraph(str(val), cell_style))
                data.append(row)

            page_inner_width = 8.5 * inch - doc.leftMargin - doc.rightMargin
            col_max_pts = []
            for col_idx, key in enumerate(keys):
                display = header_display[col_idx]
                max_w = stringWidth(str(display), header_style.fontName, header_style.fontSize)
                for r in rows:
                    w = stringWidth(str(r.get(key, "")), cell_style.fontName, cell_style.fontSize)
                    if w > max_w:
                        max_w = w
                max_w += 12
                col_max_pts.append(max_w)

            total = sum(col_max_pts)
            min_col = 0.8 * inch
            if total <= page_inner_width:
                col_widths = col_max_pts
            else:
                factor = page_inner_width / total
                col_widths = [max(min_col, w * factor) for w in col_max_pts]

            if sum(col_widths) > page_inner_width:
                over = sum(col_widths) - page_inner_width
                reduce_per_col = over / len(col_widths)
                col_widths = [max(min_col, w - reduce_per_col) for w in col_widths]

            table = Table(data, colWidths=col_widths, repeatRows=1)
            table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), HexColor('#0d6efd')),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                ("ALIGN", (0, 0), (-1, -1), "LEFT"),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("GRID", (0, 0), (-1, -1), 0.25, HexColor('#d9d9d9')),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.whitesmoke, HexColor('#f7f7f9')]),
            ]))
            elems.append(KeepTogether([table]))

        def _decorate(canvas, doc):
            canvas.saveState()
            width, height = doc.pagesize
            canvas.setFillColor(HexColor('#0d6efd'))
            canvas.rect(0, height - 72, width, 72, stroke=0, fill=1)
            canvas.setFillColor(colors.white)
            canvas.setFont('Helvetica-Bold', 14)
            canvas.drawString(doc.leftMargin, height - 48, title)
            canvas.setFont('Helvetica', 8)
            canvas.setFillColor(HexColor('#e9eefc'))
            canvas.drawString(doc.leftMargin, height - 62, f"Generado: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')} UTC")
            canvas.setStrokeColor(HexColor('#e9eefc'))
            canvas.setLineWidth(0.5)
            canvas.line(doc.leftMargin, 48, width - doc.rightMargin, 48)
            canvas.setFont('Helvetica', 8)
            canvas.setFillColor(HexColor('#6c757d'))
            canvas.drawRightString(width - doc.rightMargin, 36, f"Página {canvas.getPageNumber()}")
            canvas.restoreState()

        doc.build(elems, onFirstPage=_decorate, onLaterPages=_decorate)
        return buf.getvalue()
