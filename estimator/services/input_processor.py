def estimate_complexity(features):
    """
    Estimate project complexity based on the number of features.
    """
    feature_count = len(features)
    if feature_count <= 3:
        return "Low"
    elif 4 <= feature_count <= 7:
        return "Medium"
    else:
        return "High"


def estimate_risk(timeline):
    """
    Estimate risk level based on timeline urgency.
    Expects timeline string like '3 months'.
    """
    try:
        # Extract numeric value from timeline (e.g., "3 months" -> 3)
        months = int("".join(filter(str.isdigit, timeline)))
        if months <= 3:
            return "High"
        elif 4 <= months <= 6:
            return "Medium"
        else:
            return "Low"
    except (ValueError, TypeError):
        return "Medium"  # Default if parsing fails


def process_project_input(form_data):
    """
    Normalize and structure user input for AI processing.
    """
    features = form_data.get("features", [])
    if isinstance(features, str):
        # Handle comma-separated features if passed as a string
        features = [f.strip() for f in features.split(",") if f.strip()]

    timeline = form_data.get("timeline", "Not Defined")

    # Process team configuration
    team_configuration = {
        "predefined_roles": {},
        "custom_roles": []
    }
    
    # Map form field names to display names
    role_mapping = {
        "team_frontend": "Frontend Engineer",
        "team_backend": "Backend Engineer",
        "team_fullstack": "Full-Stack Engineer",
        "team_uiux": "UI/UX Designer",
        "team_ai_ml": "AI / ML Engineer",
        "team_data": "Data Engineer",
        "team_qa": "QA / Tester",
        "team_devops": "DevOps / Cloud Engineer",
        "team_pm": "Project Manager / Product Owner",
    }
    
    # Process predefined roles
    for field_name, display_name in role_mapping.items():
        count = int(form_data.get(field_name, "0") or "0")
        if count > 0:
            team_configuration["predefined_roles"][display_name] = count
    
    # Process custom roles
    custom_role_data = {}
    for key, value in form_data.items():
        if key.startswith("custom_role_name_"):
            index = key.replace("custom_role_name_", "")
            if index not in custom_role_data:
                custom_role_data[index] = {}
            custom_role_data[index]["name"] = value.strip()
        elif key.startswith("custom_role_count_"):
            index = key.replace("custom_role_count_", "")
            if index not in custom_role_data:
                custom_role_data[index] = {}
            try:
                custom_role_data[index]["count"] = int(value or "0")
            except (ValueError, TypeError):
                custom_role_data[index]["count"] = 0
    
    # Add valid custom roles (with both name and count > 0)
    for role_data in custom_role_data.values():
        if role_data.get("name") and role_data.get("count", 0) > 0:
            team_configuration["custom_roles"].append({
                "name": role_data["name"],
                "count": role_data["count"]
            })

    structured_data = {
        "project_type": form_data.get("project_type", "General"),
        "industry": form_data.get("industry", "Other"),
        "description": form_data.get("description", ""),
        "features": features,
        "target_users": form_data.get("target_users", "Internal"),
        "timeline": timeline,
        "budget": form_data.get("budget") or "Not Defined",
        "team_configuration": team_configuration,
        "metadata": {
            "complexity_level": estimate_complexity(features),
            "risk_buffer": estimate_risk(timeline),
        },
    }

    return structured_data
