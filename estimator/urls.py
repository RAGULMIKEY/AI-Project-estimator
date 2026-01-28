from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("estimate/", views.estimate_project, name="estimate_project"),
    path("estimate/result/", views.estimation_result, name="estimation_result"),
    path("download-pdf/", views.download_pdf, name="download_pdf"),
]
