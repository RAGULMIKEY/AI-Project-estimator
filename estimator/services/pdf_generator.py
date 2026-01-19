from io import BytesIO
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_LEFT
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    ListFlowable,
    ListItem,
)


def generate_estimation_pdf(input_data, ai_data):
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=LETTER,
        rightMargin=72,
        leftMargin=72,
        topMargin=72,
        bottomMargin=72,
    )
    styles = getSampleStyleSheet()

    # Custom Styles
    title_style = ParagraphStyle(
        "MainTitle",
        parent=styles["Heading1"],
        fontSize=24,
        spaceAfter=20,
        alignment=TA_LEFT,
    )
    section_style = ParagraphStyle(
        "SectionHeader",
        parent=styles["Heading2"],
        fontSize=16,
        spaceBefore=15,
        spaceAfter=10,
        color="#2c3e50",
    )
    label_style = ParagraphStyle(
        "Label",
        parent=styles["BodyText"],
        fontName="Helvetica-Bold",
        fontSize=10,
    )
    value_style = ParagraphStyle(
        "Value", parent=styles["BodyText"], fontSize=10, spaceAfter=8
    )

    story = []

    # Title
    story.append(Paragraph("AI Project Estimation Report", title_style))
    story.append(Spacer(1, 0.2 * inch))

    # Project Overview Section
    story.append(Paragraph("1. Project Overview", section_style))

    overview_fields = [
        ("Project Type:", input_data.get("project_type", "N/A")),
        ("Industry:", input_data.get("industry", "N/A")),
        ("Description:", input_data.get("description", "N/A")),
        ("Target Users:", input_data.get("target_users", "N/A")),
        ("Proposed Timeline:", input_data.get("timeline", "N/A")),
        ("Budget Range:", input_data.get("budget", "N/A")),
    ]

    for label, value in overview_fields:
        story.append(Paragraph(label, label_style))
        story.append(Paragraph(str(value), value_style))

    # Features
    story.append(Paragraph("Selected Features:", label_style))
    features = input_data.get("features", [])
    if features:
        feature_items = [ListItem(Paragraph(f, value_style)) for f in features]
        story.append(ListFlowable(feature_items, bulletType="bullet"))
    else:
        story.append(Paragraph("None specified", value_style))

    story.append(Spacer(1, 0.2 * inch))

    # AI Estimation Section
    story.append(Paragraph("2. AI-Driven Estimation", section_style))

    ai_fields = [
        ("Recommended Tech Stack:", ai_data.get("tech_stack", "N/A")),
        ("Estimated Timeline breakdown:", ai_data.get("timeline", "N/A")),
        ("Cost Estimation:", ai_data.get("cost_estimation", "N/A")),
        ("Recommended Team Size:", ai_data.get("team_size", "N/A")),
        ("Confidence Score:", f"{ai_data.get('confidence_score', 'N/A')}/100"),
    ]

    for label, value in ai_fields:
        story.append(Paragraph(label, label_style))
        story.append(Paragraph(str(value), value_style))

    # Risks
    story.append(Paragraph("Potential Risks:", label_style))
    risks = ai_data.get("risks", [])
    if risks:
        risk_items = [ListItem(Paragraph(r, value_style)) for r in risks]
        story.append(ListFlowable(risk_items, bulletType="bullet"))
    else:
        story.append(Paragraph("No significant risks identified.", value_style))

    # Build PDF
    doc.build(story)

    buffer.seek(0)
    return buffer
