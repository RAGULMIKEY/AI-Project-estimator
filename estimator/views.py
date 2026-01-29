from django.shortcuts import render, redirect
from django.http import FileResponse
from django.contrib.auth import logout, authenticate, login as django_login
from django.contrib import messages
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
    """Home page with user info and estimation history."""
    estimations = []
    if request.user.is_authenticated:
        from .models import Estimation
        estimations = Estimation.objects.filter(user=request.user).order_by('-created_at')[:10]
    
    return render(request, "home.html", {
        "estimations": estimations
    })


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

        # Save estimation to database if user is authenticated
        estimation_id = None
        if request.user.is_authenticated:
            from .models import Estimation
            try:
                project_type = structured_data.get("project_type", form_data.get("project_type", "Unknown"))
                industry = structured_data.get("industry", form_data.get("industry", "Unknown"))
                team_size = ai_result.get("team_size", "N/A")
                confidence_score = ai_result.get("confidence_score", 0.0)
                
                estimation = Estimation.objects.create(
                    user=request.user,
                    project_type=str(project_type),
                    industry=str(industry),
                    team_size=str(team_size),
                    confidence_score=float(confidence_score),
                    status='completed',
                    inputs=structured_data,
                    outputs=ai_result
                )
                estimation_id = str(estimation.id)
                messages.success(request, "Estimation saved to your history!")
            except Exception as e:
                # If saving fails, continue anyway (user can still see results)
                messages.warning(request, f"Estimation created but could not be saved: {str(e)}")
        else:
            # Inform guest users they can sign in to save estimations
            messages.info(request, "Sign in to save this estimation to your history!")

        # Store in session for result page and PDF generation
        request.session["input_data"] = structured_data
        request.session["ai_data"] = ai_result
        request.session["parsed_ai_data"] = parsed_ai_data
        if estimation_id:
            request.session["estimation_id"] = estimation_id
        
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


def estimation_result(request, estimation_id=None):
    """
    Dedicated page to display AI estimation results.
    Loads data from session (set during form submission) or from database (if estimation_id provided).
    """
    input_data = None
    ai_result = None
    parsed_ai_data = {}
    total_team_size = 0
    
    # If estimation_id is provided, load from database
    if estimation_id:
        from .models import Estimation
        try:
            estimation = Estimation.objects.get(id=estimation_id)
            # Check if user has access (must be the owner)
            if request.user.is_authenticated and estimation.user == request.user:
                input_data = estimation.inputs
                ai_result = estimation.outputs
                
                # Parse AI data into structured formats for display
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
                
                # Calculate total team size for display
                if input_data.get("team_configuration"):
                    team_config = input_data["team_configuration"]
                    total_team_size += sum(team_config.get("predefined_roles", {}).values())
                    total_team_size += sum(role.get("count", 0) for role in team_config.get("custom_roles", []))
            else:
                messages.error(request, "You don't have permission to view this estimation.")
                return redirect("home")
        except Estimation.DoesNotExist:
            messages.error(request, "Estimation not found.")
            return redirect("home")
    else:
        # Load from session (for newly created estimations)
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


def login_page(request):
    """Login page view."""
    if request.method == "POST":
        email = request.POST.get("email", "").strip().lower()
        password = request.POST.get("password", "")
        
        if email and password:
            # Authenticate user
            user = authenticate(request, username=email, password=password)
            if user is not None:
                django_login(request, user)
                messages.success(request, f"Welcome back, {user.name}!")
                return redirect("home")
            else:
                messages.error(request, "Invalid email or password.")
        else:
            messages.error(request, "Please provide both email and password.")
    
    return render(request, "login.html")


def logout_user(request):
    """Logout view that clears session and redirects to sign in."""
    logout(request)
    messages.success(request, "You have been logged out successfully.")
    return redirect("signin_page")


def signin_page(request):
    """Sign in/Registration page."""
    if request.user.is_authenticated:
        return redirect("home")
    
    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        email = request.POST.get("email", "").strip().lower()
        password = request.POST.get("password", "")
        confirm_password = request.POST.get("confirm_password", "")
        
        # Validation
        if not name:
            messages.error(request, "Name is required.")
            return render(request, "signin.html")
        
        if not email:
            messages.error(request, "Email is required.")
            return render(request, "signin.html")
        
        if not password:
            messages.error(request, "Password is required.")
            return render(request, "signin.html")
        
        if len(password) < 8:
            messages.error(request, "Password must be at least 8 characters long.")
            return render(request, "signin.html")
        
        if password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return render(request, "signin.html")
        
        # Check if user already exists
        from .models import User
        if User.objects.filter(email=email).exists():
            messages.error(request, "An account with this email already exists. Please login instead.")
            return redirect("login_page")
        
        # Create user
        try:
            user = User.objects.create_user(
                email=email,
                password=password,
                name=name
            )
            # Automatically log in the user after registration
            django_login(request, user)
            messages.success(request, f"Welcome, {user.name}! Your account has been created successfully.")
            return redirect("home")
        except Exception as e:
            messages.error(request, f"Registration failed: {str(e)}")
            return render(request, "signin.html")
    
    return render(request, "signin.html")
