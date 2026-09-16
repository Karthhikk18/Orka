import os
import sys
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch

def build_pdf():
    pdf_filename = r"c:\Users\karth\OneDrive\Desktop\ORKA\ORKA_Phase_0_1_Summary.pdf"
    
    doc = SimpleDocTemplate(
        pdf_filename,
        pagesize=letter,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )
    
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=22,
        leading=26,
        textColor=colors.HexColor("#1e1b4b"),
        spaceAfter=6
    )
    
    subtitle_style = ParagraphStyle(
        'DocSubTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Oblique',
        fontSize=11,
        leading=15,
        textColor=colors.HexColor("#4338ca"),
        spaceAfter=15
    )
    
    h1_style = ParagraphStyle(
        'SectionH1',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=14,
        leading=18,
        textColor=colors.HexColor("#312e81"),
        spaceBefore=14,
        spaceAfter=8,
        keepWithNext=True
    )
    
    h2_style = ParagraphStyle(
        'SectionH2',
        parent=styles['Heading3'],
        fontName='Helvetica-Bold',
        fontSize=11,
        leading=15,
        textColor=colors.HexColor("#4f46e5"),
        spaceBefore=10,
        spaceAfter=4,
        keepWithNext=True
    )

    body_style = ParagraphStyle(
        'BodyDark',
        parent=styles['BodyText'],
        fontName='Helvetica',
        fontSize=9.5,
        leading=13.5,
        textColor=colors.HexColor("#1e293b"),
        spaceAfter=6
    )
    
    bullet_style = ParagraphStyle(
        'BulletDark',
        parent=body_style,
        leftIndent=15,
        firstLineIndent=-10,
        spaceAfter=4
    )
    
    code_style = ParagraphStyle(
        'CodeStyle',
        parent=styles['Normal'],
        fontName='Courier',
        fontSize=8.5,
        leading=11,
        textColor=colors.HexColor("#0f172a"),
        backColor=colors.HexColor("#f8fafc"),
        borderColor=colors.HexColor("#e2e8f0"),
        borderWidth=0.5,
        borderPadding=6,
        spaceBefore=6,
        spaceAfter=6
    )

    table_cell = ParagraphStyle(
        'TableCell',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=11,
        textColor=colors.HexColor("#0f172a")
    )
    
    table_cell_bold = ParagraphStyle(
        'TableCellBold',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=8.5,
        leading=11,
        textColor=colors.HexColor("#1e1b4b")
    )

    table_header = ParagraphStyle(
        'TableHeader',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=9,
        leading=12,
        textColor=colors.white
    )

    story = []

    # Title & Header
    story.append(Paragraph("ORKA Platform: Phase 0 & Phase 1 Summary Report", title_style))
    story.append(Paragraph("<b>Platform North Star:</b> <i>'ORKA is a self-optimizing AI runtime that compiles, executes, monitors, and continuously improves AI workflows across models, agents, and infrastructure from a single platform.'</i>", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#6366f1"), spaceAfter=15))

    # SECTION 1: PHASE 0
    story.append(Paragraph("1. Phase 0: System Architecture & Product Blueprint", h1_style))
    story.append(Paragraph("Phase 0 established the strategic thesis, architectural foundations, security models, and monorepo structure of ORKA before writing execution code.", body_style))

    story.append(Paragraph("Key Accomplishments:", h2_style))
    story.append(Paragraph("• <b>Vision Thesis & 8 Strategic Pillars (VISION.md):</b> Shifted the paradigm from ad-hoc orchestration (LangChain, AutoGen) to a managed AI Operating System Runtime. Defined the 8 core capabilities: AI Workflow Compiler, Intelligent Model Router, Self-Optimizing Runtime, Unified AI Runtime, Multi-Layer Memory Engine, Universal Execution Graph, Built-in Telemetry, and AI OS Abstraction.", bullet_style))
    story.append(Paragraph("• <b>C4 System Architecture (Architecture.md):</b> Modeled C4 System Context, Container (FastAPI, Redpanda, Temporal, PostgreSQL, Neo4j, Qdrant, Vault), and Component diagrams.", bullet_style))
    story.append(Paragraph("• <b>Engineering Standards (ENGINEERING.md):</b> Enforced Conventional Commits, standard python/TS naming conventions, REST API versioning (`/api/v1/`), standardized JSON error payloads, and testing pyramid requirements.", bullet_style))
    story.append(Paragraph("• <b>Threat Model & Security (ThreatModel.md):</b> Identified prompt injection, memory poisoning, and tool execution vectors. Established HashiCorp Vault secrets isolation and immutable audit logs.", bullet_style))

    story.append(Spacer(1, 10))

    # SECTION 2: PHASE 1
    story.append(Paragraph("2. Phase 1: The Kernel (Goal → Compile → Execute → Result)", h1_style))
    story.append(Paragraph("Phase 1 implemented the core end-to-end execution slice: receiving a goal, compiling it into an execution graph, executing universal nodes, recording event store logs, and displaying results on a web dashboard.", body_style))

    story.append(Paragraph("Execution Architecture:", h2_style))
    story.append(Paragraph("User Goal Input  →  Orka AST Compiler  →  Universal Execution Graph  →  Event Store Trace  →  Studio Web UI", code_style))

    story.append(Paragraph("Core Components Built:", h2_style))
    story.append(Paragraph("• <b>orka-workflow Core Engine:</b> Created standalone Python package containing <code>schemas.py</code> (Orka DSL v1alpha1), <code>compiler.py</code> (goal intent parsing, DAG generation, Kahn's cycle validation, simulation metrics), and <code>executor.py</code> (universal node execution for shell, python, and http nodes).", bullet_style))
    story.append(Paragraph("• <b>orka-core FastAPI Gateway Integration:</b> Integrated AST compilation & execution engine into background worker tasks in <code>runs.py</code>. Persisted lifecycle state events (<code>WorkflowCreated</code>, <code>CompilationStarted</code>, <code>TaskExecuted</code>, <code>WorkflowCompleted</code>) into relational database tables.", bullet_style))
    story.append(Paragraph("• <b>orka-studio Web Dashboard:</b> Developed React 18 / Vite 5 web application featuring Goal Console, Progress Stepper, AST DSL Inspector, Real-time Event Trace Feed, and Output Telemetry Viewer.", bullet_style))

    story.append(Spacer(1, 10))

    # SECTION 3: DELIVERABLES TABLE
    story.append(Paragraph("3. Summary Inventory & Verification", h1_style))

    table_data = [
        [Paragraph("Deliverable", table_header), Paragraph("Location / Package", table_header), Paragraph("Verification Status", table_header)],
        [Paragraph("Vision & Product Thesis", table_cell_bold), Paragraph("VISION.md", table_cell), Paragraph("<b>PASSED</b> (Locked)", table_cell)],
        [Paragraph("C4 System Architecture", table_cell_bold), Paragraph("orka-docs/Architecture.md", table_cell), Paragraph("<b>PASSED</b> (Locked)", table_cell)],
        [Paragraph("Engineering Standards", table_cell_bold), Paragraph("ENGINEERING.md", table_cell), Paragraph("<b>PASSED</b> (Locked)", table_cell)],
        [Paragraph("Threat Model & Security", table_cell_bold), Paragraph("orka-docs/ThreatModel.md", table_cell), Paragraph("<b>PASSED</b> (Locked)", table_cell)],
        [Paragraph("Workflow AST Engine", table_cell_bold), Paragraph("orka-workflow", table_cell), Paragraph("<b>3/3 Unit Tests Passed</b>", table_cell)],
        [Paragraph("FastAPI Backend Gateway", table_cell_bold), Paragraph("orka-core", table_cell), Paragraph("<b>API & DB Verified</b>", table_cell)],
        [Paragraph("Studio Web Interface", table_cell_bold), Paragraph("orka-studio", table_cell), Paragraph("<b>Vite Build Passed</b>", table_cell)],
        [Paragraph("Platform Roadmap", table_cell_bold), Paragraph("ROADMAP.md", table_cell), Paragraph("<b>Slice 0 & 1 Complete</b>", table_cell)]
    ]

    t = Table(table_data, colWidths=[2.2*inch, 2.8*inch, 2.0*inch])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#312e81")),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
    ]))
    
    story.append(t)
    story.append(Spacer(1, 15))
    story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#cbd5e1"), spaceAfter=10))
    story.append(Paragraph("<i>Document generated automatically by ORKA Platform Agent. Ready for Phase 2: Multi-Agent Core.</i>", ParagraphStyle('FooterText', parent=body_style, fontSize=8, textColor=colors.HexColor("#64748b"))))

    doc.build(story)
    print(f"SUCCESS: PDF generated at {pdf_filename}")

if __name__ == "__main__":
    build_pdf()
