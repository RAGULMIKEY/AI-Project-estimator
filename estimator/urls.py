from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("signin/", views.signin_page, name="signin_page"),
    path("login/", views.login_page, name="login_page"),
    path("logout/", views.logout_user, name="logout_user"),
    path("estimate/", views.estimate_project, name="estimate_project"),
    path("estimate/result/", views.estimation_result, name="estimation_result"),
    path("estimate/result/<uuid:estimation_id>/", views.estimation_result, name="estimation_result_by_id"),
    path("download-pdf/", views.download_pdf, name="download_pdf"),
]
