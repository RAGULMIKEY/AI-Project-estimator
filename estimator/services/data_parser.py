"""
Utility functions to parse AI estimation data into structured formats
for both web display and PDF generation.
"""
import re


def parse_text_to_bullets(text):
    """
    Parse text into bullet points by detecting common patterns.
    Returns a list of strings.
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


def parse_timeline_data(timeline_data):
    """
    Parse timeline data into structured format.
    Handles both new structured JSON format (array of objects) and legacy string format (backward compatibility).
    
    Returns:
        list of dicts with keys: phase, duration, details
    """
    if not timeline_data or timeline_data == "N/A":
        return []
    
    # If it's already a structured list of dicts, validate and return it
    if isinstance(timeline_data, list):
        structured_phases = []
        for item in timeline_data:
            if isinstance(item, dict):
                phase_obj = {
                    "phase": item.get("phase", ""),
                    "duration": item.get("duration", ""),
                    "details": item.get("details", "")
                }
                # Only add if phase and duration are present
                if phase_obj["phase"] and phase_obj["duration"]:
                    structured_phases.append(phase_obj)
        if structured_phases:
            return structured_phases
    
    # Legacy: Parse from string format
    timeline_text = str(timeline_data)
    phases = []
    
    # Normalize line breaks
    timeline_text = timeline_text.replace('\\n', '\n').replace('\r\n', '\n')
    
    # Split into lines for processing
    lines = re.split(r'\n+', timeline_text)
    
    for line in lines:
        line = line.strip()
        if not line or len(line) < 5:
            continue
        
        # Remove bullet markers and numbering
        line = re.sub(r'^[-•*▪▫]\s+', '', line)
        line = re.sub(r'^Phase\s+\d+[:.]?\s*', '', line, flags=re.IGNORECASE)
        line = re.sub(r'^\d+[.)]\s+', '', line)
        
        # Skip summary lines
        if re.search(r'^(total|summary|estimated duration)', line, re.IGNORECASE):
            continue
        
        # Pattern 1: "Phase Name (duration)" or "Phase Name: duration"
        # Try to extract duration first
        duration_match = re.search(
            r'\(([\d\-\s]+(?:\s*(?:weeks?|months?|days?))?)\)|:\s*([\d\-\s]+(?:\s*(?:weeks?|months?|days?))?)(?:\s|$)',
            line,
            re.IGNORECASE
        )
        
        if duration_match:
            # Get duration from either group
            duration = (duration_match.group(1) or duration_match.group(2)).strip()
            
            # Extract phase name by removing duration and parentheses
            phase_name = line
            # Remove duration in parentheses
            phase_name = re.sub(r'\s*\([^)]*' + re.escape(duration) + r'[^)]*\)', '', phase_name)
            # Remove duration after colon
            phase_name = re.sub(r':\s*' + re.escape(duration) + r'(?:\s|$)', '', phase_name)
            phase_name = phase_name.strip()
            
            # Extract details (additional text in parentheses that's not the duration)
            details_match = re.findall(r'\(([^)]+)\)', line)
            details = ""
            for detail in details_match:
                if duration not in detail:  # This is additional detail, not the duration
                    details = detail
                    break
            
            if phase_name:
                phases.append({
                    "phase": phase_name,
                    "duration": duration,
                    "details": details
                })
        else:
            # No duration found, but check if line contains phase-like content
            # Look for common phase indicators
            if re.search(r'(phase|development|design|testing|deployment|requirements)', line, re.IGNORECASE):
                # Try to find any duration elsewhere in the line
                any_duration = re.search(r'([\d\-\s]+(?:\s*(?:weeks?|months?|days?))?)', line, re.IGNORECASE)
                if any_duration:
                    duration = any_duration.group(1).strip()
                    phase_name = line.replace(duration, '').strip()
                    phases.append({
                        "phase": phase_name,
                        "duration": duration,
                        "details": ""
                    })
    
    return phases


def _expand_cost_role_abbreviation(role):
    """
    Expand common single-letter or abbreviated cost role names to full descriptive names.
    """
    if not role:
        return role
    
    original_role = role.strip()
    role_upper = original_role.upper()
    
    # Mapping of common abbreviations to full names
    abbreviation_map = {
        "E": "Engineering & Development",
        "P": "Project Management",
        "PM": "Project Management",
        "U": "UI/UX Design",
        "UI": "UI/UX Design",
        "UX": "UI/UX Design",
        "F": "Frontend Development",
        "FE": "Frontend Development",
        "B": "Backend Development",
        "BE": "Backend Development",
        "A": "AI/ML Engineering",
        "AI": "AI/ML Engineering",
        "ML": "AI/ML Engineering",
        "Q": "QA & Testing",
        "QA": "QA & Testing",
        "D": "DevOps & Infrastructure",
        "DEV": "DevOps & Infrastructure",
        "DEVOPS": "DevOps & Infrastructure",
        "I": "Infrastructure & Cloud",
        "INFRA": "Infrastructure & Cloud",
        "S": "Security & Compliance",
        "SEC": "Security & Compliance",
        "C": "Compliance & Security",
        "COMP": "Compliance & Security",
    }
    
    # Check if it's a single letter or known abbreviation
    if role_upper in abbreviation_map:
        return abbreviation_map[role_upper]
    
    # If it's already a descriptive name (more than 2 characters and contains spaces or common words), return as-is
    if len(original_role) > 2 and (' ' in original_role or any(word in original_role.lower() for word in ['development', 'management', 'design', 'engineering', 'testing', 'infrastructure', 'compliance', 'security'])):
        return original_role
    
    # Return mapped value if found, otherwise return original (or "Cost Category" if single char)
    return abbreviation_map.get(role_upper, original_role if len(original_role) > 1 else "Cost Category")


def parse_cost_data(cost_data):
    """
    Parse cost estimation data into structured format.
    Handles both old string format (backward compatibility) and new structured JSON format.
    
    Returns:
        dict with keys:
            - total_budget: string
            - breakdown: list of dicts with 'role', 'percentage', 'range' keys
    """
    if not cost_data or cost_data == "N/A":
        return {
            "total_budget": "N/A",
            "breakdown": []
        }
    
    # If it's already a structured dict, return it with expanded role names
    if isinstance(cost_data, dict):
        if "total_budget" in cost_data and "breakdown" in cost_data:
            breakdown = cost_data.get("breakdown", [])
            # Expand abbreviations in breakdown items
            expanded_breakdown = []
            for item in breakdown:
                if isinstance(item, dict):
                    expanded_item = item.copy()
                    if "role" in expanded_item:
                        expanded_item["role"] = _expand_cost_role_abbreviation(expanded_item["role"])
                    expanded_breakdown.append(expanded_item)
                else:
                    expanded_breakdown.append(item)
            
            return {
                "total_budget": cost_data.get("total_budget", "N/A"),
                "breakdown": expanded_breakdown
            }
    
    # Legacy: Parse from string format
    cost_text = str(cost_data)
    breakdown = []
    
    # Try to extract structured information from text
    lines = re.split(r'\n+|;', cost_text)
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
        
        # Remove bullet markers
        line = re.sub(r'^[-•*▪▫]\s+', '', line)
        line = re.sub(r'^\d+[.)]\s+', '', line)
        
        # Try to extract role, percentage, and range
        # Pattern: "Role: 15% - $1,200 – $2,100" or "Role (15%): $1,200 – $2,100"
        role_match = re.match(
            r'^([^:()]+?)(?:\s*[:(]\s*(\d+%)?)?.*?(\$[\d,]+(?:\s*[–-]\s*\$[\d,]+)?)',
            line,
            re.IGNORECASE
        )
        
        if role_match:
            role = role_match.group(1).strip()
            # Expand abbreviations to full names
            role = _expand_cost_role_abbreviation(role)
            percentage = role_match.group(2) or ""
            cost_range = role_match.group(3)
            
            breakdown.append({
                "role": role,
                "percentage": percentage,
                "range": cost_range
            })
        elif '$' in line:
            # Fallback: just extract cost range
            cost_match = re.search(r'(\$[\d,]+(?:\s*[–-]\s*\$[\d,]+)?)', line)
            if cost_match:
                role = line.replace(cost_match.group(1), '').strip() or "Cost Item"
                # Expand abbreviations to full names
                role = _expand_cost_role_abbreviation(role)
                breakdown.append({
                    "role": role,
                    "percentage": "",
                    "range": cost_match.group(1)
                })
    
    # Extract total budget
    total_match = re.search(
        r'(?:total|budget|estimated).*?(\$[\d,]+(?:\s*[–-]\s*\$[\d,]+)?)',
        cost_text,
        re.IGNORECASE
    )
    total_budget = total_match.group(1) + " USD" if total_match else "N/A"
    
    return {
        "total_budget": total_budget,
        "breakdown": breakdown
    }


def parse_team_size_to_items(team_text):
    """
    Parse team size text into structured items.
    Returns a list of strings.
    """
    return parse_text_to_bullets(team_text)
