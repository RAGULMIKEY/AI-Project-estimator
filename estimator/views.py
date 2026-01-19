from django.shortcuts import render
from django.http import FileResponse
from .services.input_processor import process_project_input
from .services.ai_estimator import generate_ai_estimation
from .services.pdf_generator import generate_estimation_pdf


def home(request):
    return render(request, "home.html")


def estimate_project(request):
    if request.method == "POST":
        form_data = {
            "project_type": request.POST.get("project_type"),
            "industry": request.POST.get("industry"),
            "description": request.POST.get("description"),
            "features": request.POST.getlist("features"),
            "target_users": request.POST.get("target_users"),
            "timeline": request.POST.get("timeline"),
            "budget": request.POST.get("budget"),
        }

        structured_data = process_project_input(form_data)
        ai_result = generate_ai_estimation(structured_data)

        # Store in session for PDF generation
        request.session["input_data"] = structured_data
        request.session["ai_data"] = ai_result

        return render(
            request, "result.html", {"input": structured_data, "ai": ai_result}
        )

    return render(request, "estimate.html")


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
