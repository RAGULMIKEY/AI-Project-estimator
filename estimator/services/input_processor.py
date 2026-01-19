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

    structured_data = {
        "project_type": form_data.get("project_type", "General"),
        "industry": form_data.get("industry", "Other"),
        "description": form_data.get("description", ""),
        "features": features,
        "target_users": form_data.get("target_users", "Internal"),
        "timeline": timeline,
        "budget": form_data.get("budget") or "Not Defined",
        "metadata": {
            "complexity_level": estimate_complexity(features),
            "risk_buffer": estimate_risk(timeline),
        },
    }

    return structured_data
