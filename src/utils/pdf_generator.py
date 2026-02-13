from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import inch
from datetime import datetime
import os

class PDFReportGenerator:
    def __init__(self, output_path):
        self.doc = SimpleDocTemplate(
            output_path, 
            pagesize=letter,
            rightMargin=72, leftMargin=72,
            topMargin=72, bottomMargin=18
        )
        self.story = []
        self.styles = getSampleStyleSheet()
        
        # Custom styles
        self.styles.add(ParagraphStyle(
            name='LogEntry',
            parent=self.styles['Normal'],
            fontName='Courier',
            fontSize=8,
            leading=10,
            spaceAfter=0,
        ))
        
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading2'],
            fontSize=14,
            spaceAfter=12,
            textColor=colors.HexColor('#2c3e50')
        ))

    def add_title(self, title):
        p = Paragraph(title, self.styles['Title'])
        self.story.append(p)
        self.story.append(Spacer(1, 12))
        
        date_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        p = Paragraph(f"Generated: {date_str}", self.styles['Normal'])
        self.story.append(p)
        self.story.append(Spacer(1, 24))

    def add_section_header(self, text):
        self.story.append(Paragraph(text, self.styles['SectionHeader']))
        self.story.append(Spacer(1, 6))

    def add_summary_table(self, device_info, stats):
        data = [
            ["Metric", "Value"],
            ["Total Lines", f"{stats.total_lines:,}"],
            ["Error Count", f"{stats.error_count}"],
            ["Warning Count", f"{stats.warning_count}"],
            ["Duration", f"{int(datetime.now().timestamp() - stats.start_time)}s"],
        ]
        
        # Add device info if available
        if device_info:
            for k, v in device_info.items():
                data.append([k, str(v)])
                
        t = Table(data, colWidths=[2*inch, 3*inch])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (1, 0), colors.HexColor('#34495e')),
            ('TEXTCOLOR', (0, 0), (1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#ecf0f1')),
            ('GRID', (0, 0), (-1, -1), 1, colors.white),
        ]))
        self.story.append(t)
        self.story.append(Spacer(1, 24))

    def add_visual_analysis(self, graph_paths):
        if not graph_paths:
            return
            
        data = []
        row = []
        for i, path in enumerate(graph_paths):
            if os.path.exists(path):
                img = Image(path, width=3*inch, height=2*inch)
                row.append(img)
                
            if len(row) == 2:
                data.append(row)
                row = []
        
        if row:
            data.append(row)
            
        if data:
            t = Table(data)
            t.setStyle(TableStyle([
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ]))
            self.story.append(t)
            self.story.append(Spacer(1, 24))

    def add_issues_list(self, issues):
        if not issues:
            self.story.append(Paragraph("No specific hardware issues detected via patterns.", self.styles['Normal']))
            return

        for issue in issues:
            # Handle both dictionary and object formats
            pattern_name = issue.get('pattern', {}).name if isinstance(issue.get('pattern'), object) and hasattr(issue.get('pattern'), 'name') else "Unknown Issue"
            description = issue.get('pattern', {}).diagnosis if isinstance(issue.get('pattern'), object) and hasattr(issue.get('pattern'), 'diagnosis') else str(issue)
            
            text = f"<b>{pattern_name}</b><br/>{description}"
            self.story.append(Paragraph(text, self.styles['Normal']))
            self.story.append(Spacer(1, 6))
            
        self.story.append(Spacer(1, 12))

    def add_log_excerpt(self, log_lines, bookmarks=None):
        # Add bookmarks first
        if bookmarks:
            self.story.append(Paragraph("<b>Bookmarked Entries:</b>", self.styles['Normal']))
            for bm in bookmarks:
                text = f"[Line {bm.line_number}] {bm.note}: {bm.content[:100]}"
                self.story.append(Paragraph(text, self.styles['LogEntry']))
            self.story.append(Spacer(1, 12))

        # Add last 50 lines
        self.story.append(Paragraph("<b>Recent Log Activity (Last 50 lines):</b>", self.styles['Normal']))
        for line in log_lines[-50:]:
            # Sanitize line
            safe_line = line.replace('<', '&lt;').replace('>', '&gt;').strip()
            self.story.append(Paragraph(safe_line, self.styles['LogEntry']))

    def build(self):
        try:
            self.doc.build(self.story)
            return True
        except Exception as e:
            print(f"PDF Build Error: {e}")
            return False
