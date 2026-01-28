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
    
    # Try to extract phase information
    # Look for patterns like "Phase 1: 2 weeks" or "Design: 3-4 weeks"
    phase_matches = re.findall(
        r'([^:]+?):\s*([\d\-\s]+(?:\s*(?:weeks?|months?|days?))?)',
        timeline_text,
        re.IGNORECASE
    )
    
    if phase_matches:
        for phase, duration in phase_matches:
            phases.append({
                "phase": phase.strip(),
                "duration": duration.strip(),
                "details": ""
            })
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
                    phases.append({
                        "phase": phase or f"Phase {i}",
                        "duration": duration,
                        "details": ""
                    })
                else:
                    phases.append({
                        "phase": f"Phase {i}",
                        "duration": "N/A",
                        "details": line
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
