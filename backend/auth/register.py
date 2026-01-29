"""
User Registration Endpoint
Handles user registration with email, password, and name.
"""
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.contrib.auth.hashers import make_password
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from estimator.models import User


@api_view(['POST'])
def register(request):
    """
    Register a new user.
    
    Expected JSON:
    {
        "email": "user@example.com",
        "password": "securepassword",
        "name": "John Doe"
    }
    
    Returns:
    {
        "message": "User registered successfully",
        "user_id": "uuid",
        "email": "user@example.com"
    }
    """
    try:
        email = request.data.get('email', '').strip().lower()
        password = request.data.get('password', '')
        name = request.data.get('name', '').strip()
        
        # Validation
        if not email:
            return Response(
                {'error': 'Email is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if not password:
            return Response(
                {'error': 'Password is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if len(password) < 8:
            return Response(
                {'error': 'Password must be at least 8 characters long'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if not name:
            return Response(
                {'error': 'Name is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Validate email format
        try:
            validate_email(email)
        except ValidationError:
            return Response(
                {'error': 'Invalid email format'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Check if user already exists
        if User.objects.filter(email=email).exists():
            return Response(
                {'error': 'User with this email already exists'},
                status=status.HTTP_409_CONFLICT
            )
        
        # Create user (Django's create_user automatically hashes the password)
        user = User.objects.create_user(
            email=email,
            password=password,
            name=name
        )
        
        return Response(
            {
                'message': 'User registered successfully',
                'user_id': str(user.id),
                'email': user.email,
                'name': user.name
            },
            status=status.HTTP_201_CREATED
        )
    
    except Exception as e:
        return Response(
            {'error': 'Registration failed', 'detail': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
