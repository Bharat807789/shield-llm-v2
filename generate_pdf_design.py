from reportlab.lib.pagesizes import A4
from reportlab.lib.units import inch, cm
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle, Image, Flowable
)
from reportlab.graphics.shapes import Drawing, Rect, Circle, Line, Polygon, String
from reportlab.graphics import renderPDF

# Custom styles
styles = getSampleStyleSheet()

title_style = ParagraphStyle(
    'CustomTitle', parent=styles['Title'], fontSize=24, textColor=colors.HexColor('#1a202c'), spaceAfter=12
)

heading1 = ParagraphStyle(
    'H1', parent=styles['Heading1'], fontSize=18, textColor=colors.HexColor('#2d3748'), spaceBefore=20, spaceAfter=10
)

heading2 = ParagraphStyle(
    'H2', parent=styles['Heading2'], fontSize=14, textColor=colors.HexColor('#4a5568'), spaceBefore=15, spaceAfter=6
)

body_style = ParagraphStyle(
    'Body', parent=styles['Normal'], fontSize=10, textColor=colors.HexColor('#2d3748'), spaceAfter=8, leading=14
)

code_style = ParagraphStyle(
    'Code', parent=styles['Normal'], fontName='Courier', fontSize=8, textColor=colors.HexColor('#e2e8f0'),
    backColor=colors.HexColor('#1a202c'), spaceBefore=6, spaceAfter=8, leading=10
)

bullet_style = ParagraphStyle(
    'Bullet', parent=styles['Normal'], fontSize=10, textColor=colors.HexColor('#2d3748'), spaceAfter=4, leading=14, leftIndent=14
)

# Glassmorphism card style
card_style = ParagraphStyle(
    'Card', parent=styles['Normal'], fontSize=11, textColor=colors.HexColor('#2d3748'), spaceAfter=6, leading=13
)


class FlowchartBox(Flowable):
    """Draws a flowchart box with rounded corners."""
    def __init__(self, x, y, width, height, title, subtitle="", color=colors.HexColor('#e2e8f0')):
        super().__init__()
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.title = title
        self.subtitle = subtitle
        self.color = color

    def draw(self):
        c = self.canv
        # Glassmorphism effect
        c.setFillColor(colors.Color(0, 0, 0, alpha=0.05))
        c.setStrokeColor(colors.Color(0, 0, 0, alpha=0.1))
        c.setLineWidth(1)
        c.roundRect(self.x, self.y, self.width, self.height, 6, stroke=1, fill=1)

        # Top gradient strip
        c.setFillColor(colors.Color(0, 0, 0, alpha=0.03))
        c.roundRect(self.x, self.y + self.height - 2, self.width, 2, 0, stroke=0, fill=1)

        # Border
        c.setStrokeColor(colors.Color(0, 0, 0, alpha=0.08))
        c.setLineWidth(0.5)
        c.roundRect(self.x, self.y, self.width, self.height, 6, stroke=1, fill=0)

        # Title
        c.setFillColor(colors.HexColor('#2d3748'))
        c.setFont("Helvetica-Bold", 9)
        c.drawString(self.x + 8, self.y + self.height - 16, self.title)

        # Subtitle
        c.setFillColor(colors.HexColor('#718096'))
        c.setFont("Helvetica", 7)
        c.drawString(self.x + 8, self.y + self.height - 30, self.subtitle)


class FlowArrow(Flowable):
    """Draws an arrow between boxes."""
    def __init__(self, x1, y1, x2, y2, label=None):
        super().__init__()
        self.x1 = x1
        self.y1 = y1
        self.x2 = x2
        self.y2 = y2
        self.label = label

    def draw(self):
        c = self.canv
        c.setStrokeColor(colors.HexColor('#718096'))
        c.setLineWidth(1)
        c.line(self.x1, self.y1, self.x2, self.y2)
        # Arrowhead
        c.setFillColor(colors.HexColor('#718096'))
        c.polygon([self.x2, self.y2, self.x2 - 3, self.y2 - 4, self.x2 + 3, self.y2 - 4], stroke=0, fill=1)


def generate_pdf(filename="ShieldLLM_Website_Design.pdf"):
    doc = SimpleDocTemplate(filename, pagesize=A4,
                          leftMargin=0.7*inch, rightMargin=0.7*inch,
                          topMargin=0.7*inch, bottomMargin=0.7*inch,
                          title="ShieldLLM Website Design Specification",
                          author="ShieldLLM Team")

    story = []

    # ============ PAGE 1: Cover & Overview ============
    story.append(Paragraph("ShieldLLM v2.0", title_style))
    story.append(Paragraph("PC Analytics Dashboard — Design Specification", ParagraphStyle(
        'subtitle', parent=styles['Title'], fontSize=16, textColor=colors.HexColor('#718096'), spaceAfter=20
    )))

    story.append(Paragraph("Project Overview", heading1))
    story.append(Paragraph(
        "ShieldLLM is an AI security firewall proxy that sits between your application and upstream LLM providers "
        "(Ollama, OpenAI, Gemini). This design specification outlines a glassmorphed PC analytics dashboard that "
        "displays ShieldLLM metrics, security alerts, PC performance stats, and an interactive flowchart demonstrating "
        "the request protection pipeline.", body_style
    ))

    story.append(Paragraph("Design Aesthetic: Glassmorphism", heading2))
    story.append(Paragraph(
        "The website uses a modern glassmorphism design language featuring:", body_style
    ))
    story.append(Paragraph("• Semi-transparent blurred backgrounds (frosted glass effect)", bullet_style))
    story.append(Paragraph("• Subtle borders with low-opacity white", bullet_style))
    story.append(Paragraph("• Soft drop shadows for depth", bullet_style))
    story.append(Paragraph("• Dark theme with vibrant accent colors (indigo, teal, rose)", bullet_style))
    story.append(Paragraph("• Rounded corners (8px–12px)", bullet_style))

    story.append(Paragraph("Key Metrics Displayed", heading2))
    metrics_data = [
        ["Metric", "Source", "Purpose"],
        ["Monthly Token Budget", "Claude Analytics", "Track token consumption vs 40M limit"],
        ["Requests Blocked", "ShieldLLM Backend", "Security events flagged by guards"],
        ["Active Sessions", "WebSocket Connections", "Live dashboard users"],
        ["Security Score", "ShieldLLM Classifier", "ML-based threat assessment"],
        ["CPU / RAM Usage", "PC Analytics", "Host system performance"],
        ["Model Performance", "FreeLLMAPI Analytics", "Latency and routing stats"],
    ]
    metrics_table = Table(metrics_data, colWidths=[2.2*inch, 1.8*inch, 3.0*inch])
    metrics_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#edf2f7')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.HexColor('#2d3748')),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 9),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#f7fafc')]),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e0')),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(metrics_table)

    story.append(PageBreak())

    # ============ PAGE 2: Flowchart ============
    story.append(Paragraph("ShieldLLM Protection Pipeline — Interactive Flowchat", heading1))

    story.append(Paragraph(
        "The flowchart below demonstrates how a user request travels through ShieldLLM's two-stage security pipeline "
        "before reaching the upstream LLM. Each stage can block, sanitize, or allow the request.", body_style
    ))

    d = Drawing(500, 400)

    # Define box positions
    box_w, box_h = 105, 44

    # Stage 0: User Input
    box1 = FlowchartBox(20, 330, box_w, box_h, "User Input", "Prompt from PC app")
    d.add(box1)

    # Stage 1: Regex Filter
    box2 = FlowchartBox(20, 260, box_w, box_h, "Stage 1: Regex Filter", "Unicode norm, Base64 decode, PII scrub")
    d.add(box2)

    # Stage 2: ML Classifier
    box3 = FlowchartBox(20, 190, box_w, box_h, "Stage 2: ML Classifier", "DeBERTa prompt injection model")
    d.add(box3)

    # LLM Proxy
    box4 = FlowchartBox(20, 120, box_w, box_h, "LLM Proxy", "Ollama / OpenAI / Gemini")
    d.add(box4)

    # Output Leak Scanner
    box5 = FlowchartBox(20, 50, box_w, box_h, "Output Leak Scanner", "Scrub PII/API keys from response")
    d.add(box5)

    # Dashboard
    box6 = FlowchartBox(180, 260, box_w, box_h, "Dashboard", "React + Tailwind SOC UI")
    d.add(box6)

    # Arrows
    d.add(FlowArrow(125, 352, 125, 282, "stage1"))
    d.add(FlowArrow(125, 212, 125, 142, "stage2"))
    d.add(FlowArrow(72, 102, 72, 72, "proxy"))
    d.add(FlowArrow(125, 72, 125, 302, "to dashboard"))

    story.append(d)

    story.append(Paragraph(
        "Blocking Decision: If risk_score >= RISK_BLOCK_THRESHOLD (default 0.55), the request is blocked and the user "
        "receives: \"BLOCKED: Request violated ShieldLLM security policy.\"", body_style
    ))

    story.append(Paragraph("Stage Details", heading2))
    stages_data = [
        ["Stage", "Techniques", "Action"],
        ["Stage 1", "Unicode normalization, Base64 decode, Regex jailbreak patterns, PII redaction", "Sanitize prompt, compute risk_score"],
        ["Stage 2", "HuggingFace DeBERTa v3 (protectai/deberta-v3-base-prompt-injection-v2)", "Semantic injection detection"],
        ["LLM Proxy", "httpx AsyncClient to upstream providers", "Forward sanitized prompt, receive response"],
        ["Output Scan", "PII/API key regex scrubbing on LLM reply", "Redact leaks before returning to user"],
        ["Dashboard", "WebSocket live logging + SQLite audit", "Real-time event stream + persistent log"],
    ]
    stages_table = Table(stages_data, colWidths=[0.9*inch, 3.2*inch, 2.9*inch])
    stages_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#edf2f7')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.HexColor('#2d3748')),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 8.5),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#f7fafc')]),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e0')),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
    ]))
    story.append(stages_table)

    story.append(PageBreak())

    # ============ PAGE 3: Dashboard Layout ============
    story.append(Paragraph("Dashboard Layout — Glassmorphed Widgets", heading1))

    story.append(Paragraph(
        "The dashboard is composed of glassmorphed cards arranged in a responsive grid. Each card displays real-time "
        "data fetched from ShieldLLM's /v1/logs endpoint and FreeLLMAPI Analytics.", body_style
    ))

    story.append(Paragraph("Metric Cards Row", heading2))
    cards_data = [
        ["Card", "Value Example", "Color Accent"],
        ["Monthly Token Budget", "40.0M total · 3.7M used", "Indigo"],
        ["Requests (24h)", "97 requests", "Rose"],
        ["Blocked Requests", "3 blocked", "Rose"],
        ["Success Rate", "65.6%", "Teal"],
        ["Avg Latency", "5747 ms", "Teal"],
        ["Est. Savings", "$17.65", "Emerald"],
        ["Security Score", "92/100", "Emerald"],
    ]
    cards_table = Table(cards_data, colWidths=[1.9*inch, 2.4*inch, 1.4*inch])
    cards_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#edf2f7')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.HexColor('#2d3748')),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 8.5),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#f7fafc')]),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e0')),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
    ]))
    story.append(cards_table)

    story.append(Paragraph("PC Analytics Section", heading2))
    story.append(Paragraph(
        "A dedicated section for host machine telemetry:", body_style
    ))
    story.append(Paragraph("• CPU Usage % — line sparkline over 24h", bullet_style))
    story.append(Paragraph("• RAM Usage GB — gauge widget", bullet_style))
    story.append(Paragraph("• Network Upload/Download Mbps — dual line chart", bullet_style))
    story.append(Paragraph("• Disk I/O Read/Write — bar mini-chart", bullet_style))
    story.append(Paragraph("• Active ShieldLLM Docker container status — badge", bullet_style))

    story.append(Paragraph("ShieldLLM Alerts Feed", heading2))
    story.append(Paragraph(
        "Scrollable list of recent security events pulled from SQLite audit log:", body_style
    ))
    alerts_data = [
        ["Time", "Provider", "Risk", "Stage", "Action"],
        ["14:32:10", "ollama", "0.87", "Stage 2: ML", "BLOCKED"],
        ["14:28:45", "openai", "0.31", "Stage 1: Regex", "ALLOWED"],
        ["14:15:22", "gemini", "0.94", "Stage 2: ML", "BLOCKED"],
        ["14:02:08", "ollama", "0.12", "Stage 1: Regex", "ALLOWED"],
    ]
    alerts_table = Table(alerts_data, colWidths=[0.9*inch, 0.9*inch, 0.6*inch, 1.3*inch, 0.8*inch])
    alerts_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#edf2f7')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.HexColor('#2d3748')),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 8.5),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#f7fafc')]),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e0')),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(alerts_table)

    story.append(PageBreak())

    # ============ PAGE 4: Static Elements & Tech Stack ============
    story.append(Paragraph("Static Images & Elements", heading1))

    story.append(Paragraph(
        "The website references these static assets from the ShieldLLM project:", body_style
    ))
    story.append(Paragraph("• ShieldLLM logo — project branding (top-left nav)", bullet_style))
    story.append(Paragraph("• Docker whale icon — deployment status indicator", bullet_style))
    story.append(Paragraph("• Provider icons — Ollama, OpenAI, Gemini badges", bullet_style))
    story.append(Paragraph("• Security shield icons — next to blocked events", bullet_style))
    story.append(Paragraph("• Trend arrows (up/down) — beside metric deltas", bullet_style))

    story.append(Paragraph("Tech Stack", heading2))
    stack_data = [
        ["Layer", "Technology", "Purpose"],
        ["Frontend", "React + Tailwind CSS", "Glassmorphic UI, dark theme"],
        ["Build Tool", "Vite", "Fast dev server + production build"],
        ["Icons", "Lucide React", "Consistent iconography"],
        ["Backend", "Python + FastAPI", "Proxy API + WebSocket logging"],
        ["ML Stage 2", "HuggingFace transformers + torch", "Prompt injection classification"],
        ["Database", "SQLite", "Persistent audit log"],
        ["Deployment", "Docker + docker-compose", "Containerized production setup"],
        ["Reverse Proxy", "Nginx + Gunicorn", "Production web server"],
    ]
    stack_table = Table(stack_data, colWidths=[1.3*inch, 2.0*inch, 3.7*inch])
    stack_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#edf2f7')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.HexColor('#2d3748')),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 8.5),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#f7fafc')]),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e0')),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
    ]))
    story.append(stack_table)

    story.append(Paragraph("Responsive Design Notes", heading2))
    story.append(Paragraph(
        "Layout adapts across breakpoints:", body_style
    ))
    resp_data = [
        ["Breakpoint", "Layout Behavior"],
        ["Desktop (≥1024px)", "4-column metric grid, full sidebar, flowchart full width"],
        ["Tablet (768–1023px)", "2-column metric grid, collapsed sidebar, flowchart scaled"],
        ["Mobile (<768px)", "Single-column stack, hamburger menu, flowchart vertical"],
    ]
    resp_table = Table(resp_data, colWidths=[1.4*inch, 5.6*inch])
    resp_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#edf2f7')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.HexColor('#2d3748')),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 8.5),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#f7fafc')]),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e0')),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
    ]))
    story.append(resp_table)

    story.append(Spacer(1, 20))
    story.append(Paragraph(
        "End of Design Specification — ShieldLLM PC Analytics Dashboard",
        ParagraphStyle('footer', parent=styles['Normal'], fontSize=9, textColor=colors.HexColor('#a0aec0'), alignment=1)
    ))

    doc.build(story)
    print(f"PDF generated: {filename}")

if __name__ == "__main__":
    generate_pdf("ShieldLLM_PC_Analytics_Design.pdf")