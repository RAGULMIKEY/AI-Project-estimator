from django.shortcuts import render

def home(request):
    return render(request, "home.html")


def estimate_project(request):
    if request.method == "POST":
        data = {
            "project_type": request.POST.get("project_type"),
            "industry": request.POST.get("industry"),
            "description": request.POST.get("description"),
            "features": request.POST.getlist("features"),
            "target_users": request.POST.get("target_users"),
            "timeline": request.POST.get("timeline"),
            "budget": request.POST.get("budget"),
        }

        return render(request, "result.html", {"data": data})

    return render(request, "estimate.html")
