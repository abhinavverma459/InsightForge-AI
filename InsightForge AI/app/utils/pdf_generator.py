import io
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

def generate_pdf_report(df, audit_trail, ai_insights):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36)
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontSize=22,
        leading=26,
        textColor=colors.HexColor('#0F172A'),
        spaceAfter=12
    )
    
    h2_style = ParagraphStyle(
        'DocH2',
        parent=styles['Heading2'],
        fontSize=15,
        leading=18,
        textColor=colors.HexColor('#2563EB'),
        spaceBefore=14,
        spaceAfter=8
    )
    
    body_style = ParagraphStyle(
        'DocBody',
        parent=styles['Normal'],
        fontSize=10,
        leading=14,
        textColor=colors.HexColor('#334155'),
        spaceAfter=6
    )
    
    elements = []
    
    elements.append(Paragraph("AI-Powered Data Analytics Executive Report", title_style))
    elements.append(Paragraph("Automated Data Intelligence, Preprocessing Audit & Strategic Insights", body_style))
    elements.append(Spacer(1, 12))
    
    elements.append(Paragraph("1. Dataset Overview & Key Metrics", h2_style))
    summary_data = [
        ["Metric", "Value"],
        ["Total Records (Rows)", f"{len(df):,}"],
        ["Total Features (Columns)", f"{df.shape[1]}"],
        ["Missing Values", f"{df.isna().sum().sum():,}"],
        ["Numeric Columns", f"{len(df.select_dtypes(include=['number']).columns)}"],
        ["Categorical Columns", f"{len(df.select_dtypes(include=['object', 'category']).columns)}"]
    ]
    t = Table(summary_data, colWidths=[200, 300])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1E293B')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0,0), (-1,0), 6),
        ('BACKGROUND', (0,1), (-1,-1), colors.HexColor('#F8FAFC')),
        ('GRID', (0,0), (-1,-1), 1, colors.HexColor('#E2E8F0')),
    ]))
    elements.append(t)
    elements.append(Spacer(1, 12))
    
    elements.append(Paragraph("2. Data Preprocessing Audit Trail", h2_style))
    if audit_trail:
        for step in audit_trail:
            elements.append(Paragraph(f"• {step}", body_style))
    else:
        elements.append(Paragraph("No automated preprocessing actions required.", body_style))
    elements.append(Spacer(1, 12))
    
    elements.append(Paragraph("3. AI-Generated Data Insights", h2_style))
    elements.append(Paragraph("<b>Key Findings:</b>", body_style))
    for f in ai_insights.get("findings", []):
        elements.append(Paragraph(f"• {f}", body_style))
        
    elements.append(Spacer(1, 4))
    elements.append(Paragraph("<b>Identified Anomalies & Risks:</b>", body_style))
    for a in ai_insights.get("anomalies", []):
        elements.append(Paragraph(f"• {a}", body_style))
        
    elements.append(Spacer(1, 4))
    elements.append(Paragraph("<b>Observed Trends & Patterns:</b>", body_style))
    for tr in ai_insights.get("trends", []):
        elements.append(Paragraph(f"• {tr}", body_style))
        
    elements.append(Spacer(1, 4))
    elements.append(Paragraph("<b>Strategic Recommendations:</b>", body_style))
    for r in ai_insights.get("recommendations", []):
        elements.append(Paragraph(f"• {r}", body_style))
        
    doc.build(elements)
    buffer.seek(0)
    return buffer.getvalue()
