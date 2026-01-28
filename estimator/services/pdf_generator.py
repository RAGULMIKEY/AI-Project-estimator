import re
import html
from io import BytesIO
from django.template.loader import render_to_string
from xhtml2pdf import pisa


def _escape_html(text):
    """Escape HTML special characters."""
    if text is None:
        return ""
    return html.escape(str(text))


def _parse_text_to_bullets(text):
    """
    Parse text into bullet points by detecting common patterns.
    Returns a list of strings suitable for HTML <li> elements.
    """
    if not text or text == "N/A":
        return []
    
    text = str(text).strip()
    bullets = []
    
    # Split by newlines first
    lines = re.split(r'\n+', text)
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
        
        # Remove common bullet markers but preserve the content
        line = re.sub(r'^[-•*▪▫]\s+', '', line)
        line = re.sub(r'^\d+[.)]\s+', '', line)
        
        # If line is substantial, add it
        if len(line) > 3:
            bullets.append(line)
    
    # If no bullets found, try splitting by periods for long text
    if not bullets and len(text) > 50:
        sentences = re.split(r'[.!?]\s+', text)
        bullets = [s.strip() for s in sentences if len(s.strip()) > 10]
    
    # If still no bullets, return the original text as a single bullet
    if not bullets:
        bullets = [text]
    
    return bullets


def _parse_timeline_to_html_table(timeline_text):
    """
    Parse timeline text into an HTML table.
    Returns HTML string for a proper <table> element.
    """
    if not timeline_text or timeline_text == "N/A":
        return '<table><thead><tr><th class="timeline-phase">Phase</th><th class="timeline-duration">Duration</th></tr></thead><tbody><tr><td>N/A</td><td>N/A</td></tr></tbody></table>'
    
    timeline_text = str(timeline_text)
    rows = []
    
    # Try to extract phase information
    # Look for patterns like "Phase 1: 2 weeks" or "Design: 3-4 weeks"
    phases = re.findall(
        r'([^:]+?):\s*([\d\-\s]+(?:\s*(?:weeks?|months?|days?))?)',
        timeline_text,
        re.IGNORECASE
    )
    
    if phases:
        for phase, duration in phases:
            phase_escaped = _escape_html(phase.strip())
            duration_escaped = _escape_html(duration.strip())
            rows.append(f'<tr><td class="timeline-phase">{phase_escaped}</td><td class="timeline-duration"><span class="currency">{duration_escaped}</span></td></tr>')
    else:
        # Fallback: split by lines or periods
        lines = re.split(r'\n+|\.\s+', timeline_text)
        for i, line in enumerate(lines[:8], 1):  # Limit to 8 phases
            line = line.strip()
            if len(line) > 5:
                # Try to extract duration
                duration_match = re.search(
                    r'([\d\-\s]+(?:\s*(?:weeks?|months?|days?))?)',
                    line,
                    re.IGNORECASE
                )
                if duration_match:
                    duration = duration_match.group(1)
                    phase = line.replace(duration, '').strip()
                    phase_escaped = _escape_html(phase or f"Phase {i}")
                    duration_escaped = _escape_html(duration)
                    rows.append(f'<tr><td class="timeline-phase">{phase_escaped}</td><td class="timeline-duration"><span class="currency">{duration_escaped}</span></td></tr>')
                else:
                    phase_escaped = _escape_html(f"Phase {i}")
                    line_escaped = _escape_html(line)
                    rows.append(f'<tr><td class="timeline-phase">{phase_escaped}</td><td class="timeline-duration">{line_escaped}</td></tr>')
    
    if not rows:
        rows.append('<tr><td>N/A</td><td>N/A</td></tr>')
    
    table_html = f'''<table>
        <thead>
            <tr>
                <th class="timeline-phase">Phase</th>
                <th class="timeline-duration">Duration</th>
            </tr>
        </thead>
        <tbody>
            {''.join(rows)}
        </tbody>
    </table>'''
    
    return table_html


def _parse_cost_to_html_list(cost_text):
    """
    Parse cost estimation text into HTML bullet list.
    Ensures currency values don't break across lines.
    """
    if not cost_text or cost_text == "N/A":
        return '<p>N/A</p>'
    
    cost_text = str(cost_text)
    bullets = []
    
    # Look for cost patterns - split by newlines, semicolons, or numbered lists
    lines = re.split(r'\n+|;', cost_text)
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
        
        # Remove bullet markers
        line = re.sub(r'^[-•*▪▫]\s+', '', line)
        line = re.sub(r'^\d+[.)]\s+', '', line)
        
        # Protect currency values with spans
        # Find all currency patterns and wrap them
        line = re.sub(
            r'(\$[\d,]+(?:\s*[–-]\s*\$[\d,]+)?)',
            r'<span class="currency">\1</span>',
            line
        )
        
        # If line contains dollar amounts or is substantial, add it
        if '$' in line or len(line) > 15:
            bullets.append(line)
    
    # If no bullets found, try to extract key cost information
    if not bullets:
        # Look for total cost range
        total_match = re.search(
            r'(\$[\d,]+(?:\s*[–-]\s*\$[\d,]+)?)',
            cost_text
        )
        if total_match:
            cost_value = total_match.group(1)
            bullets.append(f'Total Estimated Cost: <span class="currency">{cost_value}</span>')
        else:
            # Wrap any currency in the text
            cost_text_escaped = re.sub(
                r'(\$[\d,]+(?:\s*[–-]\s*\$[\d,]+)?)',
                r'<span class="currency">\1</span>',
                _escape_html(cost_text)
            )
            bullets.append(cost_text_escaped)
    
    if not bullets:
        return '<p>N/A</p>'
    
    # Create HTML list
    list_items = ''.join([f'<li class="cost-item">{bullet}</li>' for bullet in bullets])
    return f'<ul>{list_items}</ul>'


def _parse_text_to_html_list(text, list_class=""):
    """
    Parse text into HTML bullet list.
    """
    if not text or text == "N/A":
        return '<p>N/A</p>'
    
    bullets = _parse_text_to_bullets(text)
    
    if not bullets:
        return f'<p>{_escape_html(str(text))}</p>'
    
    # Escape HTML in bullets
    escaped_bullets = [_escape_html(bullet) for bullet in bullets]
    list_items = ''.join([f'<li>{bullet}</li>' for bullet in escaped_bullets])
    
    class_attr = f' class="{list_class}"' if list_class else ''
    return f'<ul{class_attr}>{list_items}</ul>'


def _format_confidence_score(confidence_score):
    """
    Format confidence score with appropriate styling.
    """
    if confidence_score == "N/A" or confidence_score is None:
        return '<p>N/A</p>'
    
    try:
        score = int(confidence_score)
    except (ValueError, TypeError):
        return f'<p>{_escape_html(str(confidence_score))}</p>'
    
    # Determine confidence level
    if score >= 80:
        confidence_class = "confidence-high"
        confidence_label = "High Confidence"
    elif score >= 60:
        confidence_class = "confidence-moderate"
        confidence_label = "Moderate Confidence"
    else:
        confidence_class = "confidence-low"
        confidence_label = "Lower Confidence"
    
    return f'<div class="confidence-score {confidence_class}">{score}/100 ({confidence_label})</div>'


def _format_team_configuration(team_config):
    """
    Format team configuration into HTML.
    """
    if not team_config:
        return '<p>No team configuration provided.</p>'
    
    html_parts = []
    
    # Predefined roles
    predefined = team_config.get("predefined_roles", {})
    if predefined:
        html_parts.append('<h3>Predefined Roles</h3>')
        html_parts.append('<ul>')
        for role, count in predefined.items():
            html_parts.append(f'<li>{_escape_html(role)}: {count} {"person" if count == 1 else "people"}</li>')
        html_parts.append('</ul>')
    
    # Custom roles
    custom_roles = team_config.get("custom_roles", [])
    if custom_roles:
        html_parts.append('<h3>Custom Roles</h3>')
        html_parts.append('<ul>')
        for role in custom_roles:
            name = role.get("name", "Unknown")
            count = role.get("count", 0)
            html_parts.append(f'<li>{_escape_html(name)}: {count} {"person" if count == 1 else "people"}</li>')
        html_parts.append('</ul>')
    
    if not html_parts:
        return '<p>No team configuration provided.</p>'
    
    return ''.join(html_parts)


def _format_team_impact_analysis(team_impact):
    """
    Format team impact analysis into HTML.
    """
    if not team_impact:
        return '<p>No team impact analysis available.</p>'
    
    if isinstance(team_impact, list) and team_impact:
        return '<ul>' + ''.join([f'<li>{_escape_html(str(impact))}</li>' for impact in team_impact]) + '</ul>'
    elif isinstance(team_impact, str) and team_impact:
        return _parse_text_to_html_list(team_impact)
    else:
        return '<p>No team impact analysis available.</p>'


def generate_estimation_pdf(input_data, ai_data):
    """
    Generate PDF report from input and AI estimation data using HTML-to-PDF conversion.
    """
    # Parse AI data into structured HTML
    tech_stack_html = _parse_text_to_html_list(ai_data.get("tech_stack", "N/A"))
    
    timeline_table_html = _parse_timeline_to_html_table(ai_data.get("timeline", "N/A"))
    
    cost_estimation_html = _parse_cost_to_html_list(ai_data.get("cost_estimation", "N/A"))
    
    team_size_html = _parse_text_to_html_list(ai_data.get("team_size", "N/A"))
    
    confidence_score_html = _format_confidence_score(ai_data.get("confidence_score", "N/A"))
    
    # Handle risks - could be list or string
    risks = ai_data.get("risks", [])
    if isinstance(risks, list) and risks:
        risks_html = '<ul>' + ''.join([f'<li>{_escape_html(str(risk))}</li>' for risk in risks]) + '</ul>'
    elif isinstance(risks, str) and risks:
        risks_html = _parse_text_to_html_list(risks)
    else:
        risks_html = '<p>No significant risks identified.</p>'
    
    # Format team configuration
    team_config_html = ""
    if input_data.get("team_configuration"):
        team_config_html = _format_team_configuration(input_data["team_configuration"])
    
    # Format team impact analysis
    team_impact_html = _format_team_impact_analysis(ai_data.get("team_impact_analysis", []))
    
    # Format explanation
    explanation = ai_data.get("explanation", [])
    if isinstance(explanation, list) and explanation:
        explanation_html = '<ul>' + ''.join([f'<li>{_escape_html(str(item))}</li>' for item in explanation]) + '</ul>'
    else:
        explanation_html = '<p>No explanation available.</p>'
    
    # Render HTML template
    html_content = render_to_string(
        'pdf_report.html',
        {
            'input': input_data,
            'tech_stack_html': tech_stack_html,
            'timeline_table_html': timeline_table_html,
            'cost_estimation_html': cost_estimation_html,
            'team_size_html': team_size_html,
            'team_config_html': team_config_html,
            'team_impact_html': team_impact_html,
            'confidence_score_html': confidence_score_html,
            'explanation_html': explanation_html,
            'risks_html': risks_html,
        }
    )
    
    # Convert HTML to PDF using xhtml2pdf
    buffer = BytesIO()
    
    # Generate PDF
    pisa_status = pisa.CreatePDF(
        html_content,
        dest=buffer,
        encoding='utf-8'
    )
    
    # Check for errors
    if pisa_status.err:
        raise Exception(f"PDF generation error: {pisa_status.err}")
    
    buffer.seek(0)
    return buffer
