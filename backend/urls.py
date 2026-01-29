"""
Backend API URL Configuration
Routes for authentication and estimation endpoints.
"""
from django.urls import path, include
from backend.auth import register, login
from backend.estimations import create, list, getById, duplicate

urlpatterns = [
    # Authentication endpoints
    path('auth/register', register.register, name='register'),
    path('auth/login', login.login, name='login'),
    
    # Estimation endpoints
    path('estimations/create', create.create_estimation, name='create_estimation'),
    path('estimations/list', list.list_estimations, name='list_estimations'),
    path('estimations/getById/<uuid:estimation_id>', getById.get_estimation_by_id, name='get_estimation_by_id'),
    path('estimations/duplicate', duplicate.duplicate_estimation, name='duplicate_estimation'),
]
