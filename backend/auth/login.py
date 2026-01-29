"""
User Login Endpoint
Handles user authentication and JWT token generation.
"""
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from estimator.models import User


@api_view(['POST'])
def login(request):
    """
    Authenticate user and generate JWT token.
    
    Expected JSON:
    {
        "email": "user@example.com",
        "password": "securepassword"
    }
    
    Returns:
    {
        "message": "Login successful",
        "access_token": "jwt_token",
        "refresh_token": "refresh_token",
        "user": {
            "id": "uuid",
            "email": "user@example.com",
            "name": "John Doe"
        }
    }
    """
    try:
        email = request.data.get('email', '').strip().lower()
        password = request.data.get('password', '')
        
        # Validation
        if not email or not password:
            return Response(
                {'error': 'Email and password are required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Authenticate user
        # Django's authenticate uses USERNAME_FIELD (email) and password
        user = authenticate(request, username=email, password=password)
        
        if user is None:
            return Response(
                {'error': 'Invalid email or password'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        # Generate JWT tokens
        refresh = RefreshToken.for_user(user)
        access_token = str(refresh.access_token)
        refresh_token = str(refresh)
        
        return Response(
            {
                'message': 'Login successful',
                'access_token': access_token,
                'refresh_token': refresh_token,
                'user': {
                    'id': str(user.id),
                    'email': user.email,
                    'name': user.name
                }
            },
            status=status.HTTP_200_OK
        )
    
    except Exception as e:
        return Response(
            {'error': 'Login failed', 'detail': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
