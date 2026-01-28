from django.shortcuts import render, redirect
from django.http import FileResponse
from .services.input_processor import process_project_input
from .services.ai_estimator import generate_ai_estimation
from .services.pdf_generator import generate_estimation_pdf
from .services.data_parser import (
    parse_text_to_bullets,
    parse_timeline_data,
    parse_cost_data,
    parse_team_size_to_items,
)


def home(request):
    return render(request, "home.html")


def estimate_project(request):
    if request.method == "POST":
        # Collect all form data including team configuration
        form_data = dict(request.POST.items())
        form_data["features"] = request.POST.getlist("features")
        
        # Handle custom project type
        if form_data.get("project_type") == "Custom Project Type":
            custom_project_type = request.POST.get("custom_project_type", "").strip()
            if custom_project_type:
                form_data["project_type"] = custom_project_type
            else:
                form_data["project_type"] = "Custom Project Type"
        
        # Handle custom industry
        if form_data.get("industry") == "Custom Industry":
            custom_industry = request.POST.get("custom_industry", "").strip()
            if custom_industry:
                form_data["industry"] = custom_industry
            else:
                form_data["industry"] = "Custom Industry"
        
        # Collect team configuration fields
        team_fields = [
            "team_frontend", "team_backend", "team_fullstack", "team_uiux",
            "team_ai_ml", "team_data", "team_qa", "team_devops", "team_pm"
        ]
        for field in team_fields:
            form_data[field] = request.POST.get(field, "0")
        
        # Collect custom roles
        custom_role_data = {}
        for key, value in request.POST.items():
            if key.startswith("custom_role_name_") or key.startswith("custom_role_count_"):
                custom_role_data[key] = value
        form_data.update(custom_role_data)

        structured_data = process_project_input(form_data)
        ai_result = generate_ai_estimation(structured_data)

        # Parse AI data into structured formats for display
        parsed_ai_data = {}
        if not ai_result.get("error"):
            parsed_ai_data = {
                "tech_stack_bullets": parse_text_to_bullets(ai_result.get("tech_stack", "N/A")),
                "timeline_phases": parse_timeline_data(ai_result.get("timeline", [])),
                "cost_data": parse_cost_data(ai_result.get("cost_estimation", "N/A")),
                "team_items": parse_team_size_to_items(ai_result.get("team_size", "N/A")),
                "team_impact_analysis": ai_result.get("team_impact_analysis", []),
                "risks": ai_result.get("risks", []),
                "confidence_score": ai_result.get("confidence_score", 0),
                "explanation": ai_result.get("explanation", []),
            }

        # Store in session for result page and PDF generation
        request.session["input_data"] = structured_data
        request.session["ai_data"] = ai_result
        request.session["parsed_ai_data"] = parsed_ai_data
        
        # Calculate total team size for display
        total_team_size = 0
        if structured_data.get("team_configuration"):
            team_config = structured_data["team_configuration"]
            total_team_size += sum(team_config.get("predefined_roles", {}).values())
            total_team_size += sum(role.get("count", 0) for role in team_config.get("custom_roles", []))
        request.session["total_team_size"] = total_team_size
        
        # CRITICAL: Redirect to dedicated result page
        # DO NOT render results here - this ensures true page separation
        return redirect("estimation_result")

    # GET request: Only render the input form, no results
    return render(request, "estimate.html")


def estimation_result(request):
    """
    Dedicated page to display AI estimation results.
    Loads data from session (set during form submission).
    """
    input_data = request.session.get("input_data")
    ai_result = request.session.get("ai_data")
    parsed_ai_data = request.session.get("parsed_ai_data", {})
    total_team_size = request.session.get("total_team_size", 0)
    
    # If no estimation data found, redirect to input page
    if not input_data or not ai_result:
        return redirect("estimate_project")
    
    return render(
        request,
        "result.html",
        {
            "input": input_data,
            "ai": ai_result,
            "parsed_ai": parsed_ai_data,
            "total_team_size": total_team_size,
        }
    )


def download_pdf(request):
    input_data = request.session.get("input_data")
    ai_data = request.session.get("ai_data")

    if not input_data or not ai_data:
        return render(
            request,
            "home.html",
            {"error": "No estimation data found. Please run an estimation first."},
        )

    pdf_buffer = generate_estimation_pdf(input_data, ai_data)

    return FileResponse(
        pdf_buffer,
        as_attachment=True,
        filename="AI_Project_Estimation.pdf",
        content_type="application/pdf",
    )
