"""
JWT Authentication Middleware Helper
Helper functions for JWT authentication.
Note: Django REST Framework handles JWT authentication automatically via
rest_framework_simplejwt.authentication.JWTAuthentication.
This module provides helper utilities.
"""
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import InvalidToken, TokenError


def get_user_from_token(request):
    """
    Helper function to extract and validate user from JWT token in request.
    Used when manual token validation is needed.
    """
    jwt_auth = JWTAuthentication()
    try:
        header = jwt_auth.get_header(request)
        if header is None:
            return None
        
        raw_token = jwt_auth.get_raw_token(header)
        validated_token = jwt_auth.get_validated_token(raw_token)
        user = jwt_auth.get_user(validated_token)
        return user
    except (InvalidToken, TokenError):
        return None


def get_user_from_request(request):
    """
    Helper function to get user from request.
    DRF automatically attaches user to request.user when authenticated.
    """
    if hasattr(request, 'user') and request.user.is_authenticated:
        return request.user
    return None
