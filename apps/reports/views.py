from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from django.contrib.auth.decorators import login_required
from datasource.models import DataSource
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
import pandas as pd
import io

@login_required
def generate_pdf_report(request, pk):
    data_source = get_object_or_404(DataSource, pk=pk)
    
    # Create a file-like buffer to receive PDF data
    buffer = io.BytesIO()
    
    # Create the PDF object, using the buffer as its "file."
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    elements = []
    
    styles = getSampleStyleSheet()
    title_style = styles['Heading1']
    normal_style = styles['Normal']
    
    # Title
    elements.append(Paragraph(f"BI Platform Report: {data_source.name}", title_style))
    elements.append(Spacer(1, 12))
    
    # Meta Information
    elements.append(Paragraph(f"Source Type: {data_source.get_source_type_display()}", normal_style))
    elements.append(Paragraph(f"Uploaded By: {data_source.uploaded_by.username}", normal_style))
    elements.append(Paragraph(f"Generated On: {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}", normal_style))
    elements.append(Spacer(1, 24))
    
    # Data Preview Table
    if data_source.file:
        try:
            if data_source.source_type == 'csv':
                df = pd.read_csv(data_source.file.path).head(15)
            elif data_source.source_type == 'excel':
                df = pd.read_excel(data_source.file.path).head(15)
            
            # Convert DF to list of lists for ReportLab Table
            data = [df.columns.to_list()] + df.values.tolist()
            
            # Simple table styling
            t = Table(data)
            t.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            elements.append(Paragraph("Data Preview (First 15 rows):", styles['Heading2']))
            elements.append(Spacer(1, 12))
            elements.append(t)
        except Exception as e:
            elements.append(Paragraph(f"Error reading data: {str(e)}", normal_style))
    
    # Build PDF
    doc.build(elements)
    
    # FileResponse sets the Content-Disposition header so that browsers
    # present the option to save the file.
    buffer.seek(0)
    return HttpResponse(buffer, content_type='application/pdf')
