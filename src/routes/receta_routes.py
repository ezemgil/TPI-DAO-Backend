from flask import Blueprint, request, jsonify, make_response
from ..repositories.receta_repository import RecetaRepository
import datetime
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.units import inch
import io
import os
from string import Template

receta_bp = Blueprint("receta_bp", __name__)
repo = RecetaRepository()

receta_bp = Blueprint("receta_bp", __name__)
repo = RecetaRepository()


@receta_bp.route("/", methods=["GET"])
def list_recetas():
    page = int(request.args.get("page", 1))
    per_page = int(request.args.get("per_page", 10))
    filters = {}
    for k, v in request.args.items():
        if k in ("page", "per_page"):
            continue
        filters[k] = v
    res = repo.get_all(page=page, per_page=per_page, filters=filters or None)
    return jsonify(res)


@receta_bp.route("/<int:entity_id>", methods=["GET"])
def get_receta(entity_id: int):
    row = repo.get_by_id(entity_id)
    if row is None:
        return make_response(jsonify({"error": "not found"}), 404)
    return jsonify(row)


@receta_bp.route("/", methods=["POST"])
def create_receta():
    data = request.get_json() or {}
    new_id = repo.create(data)
    return jsonify({"id": new_id}), 201


@receta_bp.route("/<int:entity_id>", methods=["PUT"])
def update_receta(entity_id: int):
    data = request.get_json() or {}
    cnt = repo.update(entity_id, data)
    return jsonify({"updated": cnt})


@receta_bp.route("/<int:entity_id>", methods=["DELETE"])
def delete_receta(entity_id: int):
    cnt = repo.delete(entity_id)
    return jsonify({"deleted": cnt})


@receta_bp.route("/<int:entity_id>/html", methods=["GET"])
def export_receta_html(entity_id: int):
    receta = repo.get_by_id(entity_id)
    if receta is None:
        return make_response(jsonify({"error": "Receta not found"}), 404)
    
    # Load template
    template_path = os.path.join(os.path.dirname(__file__), '..', 'templates', 'receta_template.html')
    with open(template_path, 'r', encoding='utf-8') as f:
        template_content = f.read()
    
    template = Template(template_content)
    
    # Build template variables
    template_vars = {
        'id_receta': receta['id_receta'],
        'fecha_html': '',
        'hora_html': '',
        'medico_html': '',
        'paciente_html': '',
        'prescripcion_html': '',
        'signature_html': '',
        'fecha_actual': datetime.datetime.now().strftime('%d/%m/%Y %H:%M')
    }
    
    # Add fecha and hora
    if receta.get('turno') and receta['turno'].get('fecha'):
        from dateutil import parser
        try:
            fecha_obj = parser.parse(receta['turno']['fecha'])
            template_vars['fecha_html'] = f"""
            <div>
                <div class="label">Fecha de Emisión</div>
                <div class="value">{fecha_obj.strftime('%d/%m/%Y')}</div>
            </div>"""
        except:
            pass
    
    if receta.get('turno') and receta['turno'].get('hora'):
        template_vars['hora_html'] = f"""
            <div>
                <div class="label">Hora</div>
                <div class="value">{receta['turno']['hora']}</div>
            </div>"""
    
    # Add medico section
    if receta.get('medico'):
        medico = receta['medico']
        especialidades_html = ''
        if medico.get('especialidades'):
            especialidades = medico['especialidades']
            if isinstance(especialidades, str):
                especialidades = [esp.strip() for esp in especialidades.split(',')]
            elif not isinstance(especialidades, list):
                especialidades = [str(especialidades)]
            especialidades_html = f"""
                    <div class="info-item">
                        <div class="info-label">Especialidades</div>
                        <div class="badges">
                            {' '.join([f'<span class="badge">{esp}</span>' for esp in especialidades])}
                        </div>
                    </div>"""
        
        template_vars['medico_html'] = f"""
            <!-- Médico Section -->
            <div class="section">
                <div class="section-title">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <path d="M12 2v20M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/>
                    </svg>
                    Médico Prescriptor
                </div>
                <div class="info-grid">
                    <div class="info-item" style="grid-column: span 2;">
                        <div class="info-label">Nombre Completo</div>
                        <div class="info-value">Dr. {medico.get('apellido', '')}, {medico.get('nombre', '')}</div>
                    </div>
                    <div class="info-item">
                        <div class="info-label">Matrícula Profesional</div>
                        <div class="info-value">{medico.get('matricula', 'N/A')}</div>
                    </div>{especialidades_html}
                </div>
            </div>"""
    
    # Add paciente section
    if receta.get('paciente'):
        paciente = receta['paciente']
        email_html = ''
        if paciente.get('email'):
            email_html = f"""
                    <div class="info-item">
                        <div class="info-label">Email</div>
                        <div class="info-value">{paciente['email']}</div>
                    </div>"""
        
        template_vars['paciente_html'] = f"""
            <!-- Paciente Section -->
            <div class="section">
                <div class="section-title">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/>
                        <circle cx="12" cy="7" r="4"/>
                    </svg>
                    Datos del Paciente
                </div>
                <div class="info-grid">
                    <div class="info-item" style="grid-column: span 2;">
                        <div class="info-label">Nombre Completo</div>
                        <div class="info-value">{paciente.get('apellido', '')}, {paciente.get('nombre', '')}</div>
                    </div>
                    <div class="info-item">
                        <div class="info-label">Documento</div>
                        <div class="info-value">{paciente.get('tipo_documento', 'DNI')} {paciente.get('nro_documento', 'N/A')}</div>
                    </div>{email_html}
                </div>
            </div>"""
    
    # Add prescription section
    detalle = receta.get('detalle', '') or 'Sin detalle de prescripción'
    empty_class = 'empty' if not receta.get('detalle') else ''
    
    template_vars['prescripcion_html'] = f"""
            <!-- Prescripción Section -->
            <div class="section">
                <div class="section-title">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <rect x="3" y="3" width="18" height="18" rx="2"/>
                        <path d="M9 11h6M9 15h6"/>
                    </svg>
                    Detalle de Prescripción
                </div>
                <div class="prescription-box {empty_class}">
                    {detalle}
                </div>
            </div>"""
    
    # Add signature
    if receta.get('medico'):
        medico = receta['medico']
        template_vars['signature_html'] = f"""
            <!-- Firma Section -->
            <div class="signature-section">
                <div class="signature">
                    <div class="signature-box">
                        <div class="signature-line"></div>
                        <div class="signature-name">Dr. {medico.get('apellido', '')}, {medico.get('nombre', '')}</div>
                        <div class="signature-details">Mat. {medico.get('matricula', 'N/A')}</div>
                    </div>
                </div>
            </div>"""
    
    # Generate HTML
    html_content = template.safe_substitute(template_vars)
    
    response = make_response(html_content)
    response.headers['Content-Type'] = 'text/html; charset=utf-8'
    response.headers['Content-Disposition'] = f'inline; filename=receta_{receta["id_receta"]}.html'
    return response


@receta_bp.route("/<int:entity_id>/pdf", methods=["GET"])
def export_receta_pdf(entity_id: int):
    receta = repo.get_by_id(entity_id)
    if receta is None:
        return make_response(jsonify({"error": "Receta not found"}), 404)
    
    # Create PDF buffer
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=20, bottomMargin=20, leftMargin=20, rightMargin=20)
    styles = getSampleStyleSheet()
    
    # Custom styles to match frontend
    title_style = ParagraphStyle(
        'TitleStyle',
        parent=styles['Heading1'],
        fontSize=20,
        spaceAfter=10,
        alignment=1,  # Center
        textColor=colors.HexColor('#ec4899'),
        fontName='Helvetica-Bold'
    )
    
    subtitle_style = ParagraphStyle(
        'SubtitleStyle',
        parent=styles['Normal'],
        fontSize=12,
        spaceAfter=20,
        alignment=1,
        textColor=colors.HexColor('#9d174d')
    )
    
    section_title_style = ParagraphStyle(
        'SectionTitle',
        parent=styles['Heading2'],
        fontSize=14,
        spaceAfter=15,
        textColor=colors.HexColor('#ec4899'),
        fontName='Helvetica-Bold',
        borderWidth=0,
        borderPadding=5
    )
    
    label_style = ParagraphStyle(
        'LabelStyle',
        parent=styles['Normal'],
        fontSize=10,
        textColor=colors.HexColor('#9d174d'),
        fontName='Helvetica-Bold'
    )
    
    value_style = ParagraphStyle(
        'ValueStyle',
        parent=styles['Normal'],
        fontSize=12,
        spaceAfter=5
    )
    
    prescription_style = ParagraphStyle(
        'PrescriptionStyle',
        parent=styles['Normal'],
        fontSize=12,
        leftIndent=0,
        rightIndent=0,
        spaceAfter=20,
        leading=16
    )
    
    signature_style = ParagraphStyle(
        'SignatureStyle',
        parent=styles['Normal'],
        fontSize=12,
        alignment=2,  # Right
        spaceAfter=5
    )
    
    footer_style = ParagraphStyle(
        'FooterStyle',
        parent=styles['Normal'],
        fontSize=10,
        alignment=1,
        textColor=colors.HexColor('#9d174d')
    )
    
    story = []
    
    # Header with logo and title (simulated with text since we can't easily embed images in ReportLab without PIL)
    # In a real implementation, you'd use PIL to load the logo image
    
    # Main title
    story.append(Paragraph("Hola! Salud", title_style))
    story.append(Paragraph("RECETA MÉDICA ELECTRÓNICA", title_style))
    story.append(Paragraph("Prescripción Médica Profesional", subtitle_style))
    
    # Receta info bar (like frontend)
    if receta.get('turno'):
        turno = receta['turno']
        info_data = []
        
        # Create a table for the header info
        info_table_data = [[
            Paragraph(f"<b>ID Receta:</b> #{receta['id_receta']}", value_style),
            Paragraph(f"<b>Fecha de Emisión:</b><br/>{turno.get('fecha', 'N/A')}", value_style),
            Paragraph(f"<b>Hora:</b><br/>{turno.get('hora', 'N/A')}", value_style)
        ]]
        
        info_table = Table(info_table_data, colWidths=[2*inch, 2.5*inch, 1.5*inch])
        info_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#fdf2f8')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
            ('ALIGN', (0, 0), (-1, 0), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#fbcfe8')),
            ('VALIGN', (0, 0), (-1, -1), 'TOP')
        ]))
        
        story.append(info_table)
        story.append(Spacer(1, 20))
    
    # Médico section (matching frontend)
    if receta.get('medico'):
        medico = receta['medico']
        story.append(Paragraph("Medico Prescriptor", section_title_style))
        
        # Name
        story.append(Paragraph(f"Dr. {medico.get('apellido', '')}, {medico.get('nombre', '')}", value_style))
        
        # Matrícula and specialties in a table
        medico_info = []
        medico_info.append([Paragraph("Matrícula Profesional:", label_style), Paragraph(medico.get('matricula', 'N/A'), value_style)])
        
        # Specialties as individual badges (matching frontend)
        if medico.get('especialidades'):
            especialidades = medico['especialidades']
            if isinstance(especialidades, str):
                especialidades = [esp.strip() for esp in especialidades.split(',')]
            elif not isinstance(especialidades, list):
                especialidades = [str(especialidades)]
            
            if especialidades:
                badges_text = " • ".join([f"[{esp}]" for esp in especialidades])
                medico_info.append([Paragraph("Especialidades:", label_style), Paragraph(badges_text, value_style)])
        
        if medico_info:
            medico_table = Table(medico_info, colWidths=[2*inch, 4*inch])
            medico_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#fdf2f8')),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#fbcfe8')),
                ('VALIGN', (0, 0), (-1, -1), 'TOP')
            ]))
            story.append(medico_table)
        
        story.append(Spacer(1, 15))
    
    # Paciente section (matching frontend)
    if receta.get('paciente'):
        paciente = receta['paciente']
        story.append(Paragraph("Datos del Paciente", section_title_style))
        
        # Name
        story.append(Paragraph(f"{paciente.get('apellido', '')}, {paciente.get('nombre', '')}", value_style))
        
        # Document and email in a table
        paciente_info = []
        paciente_info.append([Paragraph("Documento:", label_style), Paragraph(f"{paciente.get('tipo_documento', 'DNI')} {paciente.get('nro_documento', 'N/A')}", value_style)])
        
        if paciente.get('email'):
            paciente_info.append([Paragraph("Email:", label_style), Paragraph(paciente['email'], value_style)])
        
        if paciente_info:
            paciente_table = Table(paciente_info, colWidths=[2*inch, 4*inch])
            paciente_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#fdf2f8')),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#fbcfe8')),
                ('VALIGN', (0, 0), (-1, -1), 'TOP')
            ]))
            story.append(paciente_table)
        
        story.append(Spacer(1, 15))
    
    # Prescription section (matching frontend gradient box)
    story.append(Paragraph("Detalle de Prescripcion", section_title_style))
    
    detalle = receta.get('detalle', '') or 'Sin detalle de prescripción'
    
    # Create a prescription box (simulated with background color)
    prescription_table = Table([[Paragraph(detalle, prescription_style)]], colWidths=[6.5*inch])
    prescription_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#f9fafb')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 12),
        ('TOPPADDING', (0, 0), (-1, -1), 20),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 20),
        ('LEFTPADDING', (0, 0), (-1, -1), 20),
        ('RIGHTPADDING', (0, 0), (-1, -1), 20),
        ('GRID', (0, 0), (-1, -1), 2, colors.HexColor('#e5e7eb'))
    ]))
    
    story.append(prescription_table)
    story.append(Spacer(1, 30))
    
    # Signature section (matching frontend)
    if receta.get('medico'):
        medico = receta['medico']
        story.append(Spacer(1, 20))
        
        # Create signature line and text
        signature_data = [[
            "",
            Paragraph(f"Dr. {medico.get('apellido', '')}, {medico.get('nombre', '')}<br/><font size='10'>Mat. {medico.get('matricula', 'N/A')}</font>", signature_style)
        ]]
        
        signature_table = Table(signature_data, colWidths=[4*inch, 2.5*inch])
        signature_table.setStyle(TableStyle([
            ('LINEABOVE', (1, 0), (1, 0), 2, colors.black),
            ('ALIGN', (1, 0), (1, 0), 'CENTER'),
            ('VALIGN', (1, 0), (1, 0), 'BOTTOM'),
            ('TOPPADDING', (1, 0), (1, 0), 10)
        ]))
        
        story.append(signature_table)
    
    # Footer (matching frontend)
    story.append(Spacer(1, 40))
    story.append(Paragraph("Este documento constituye una receta médica electrónica con validez legal.", footer_style))
    story.append(Paragraph(f"Generado por Hola! Salud el {datetime.datetime.now().strftime('%d/%m/%Y %H:%M')}", footer_style))
    
    # Build PDF
    doc.build(story)
    buffer.seek(0)
    
    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = f'attachment; filename=receta_{receta["id_receta"]}.pdf'
    return response
