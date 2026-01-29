"""
Create Estimation Endpoint
Protected route that creates a new estimation for the authenticated user.
"""
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.authentication import JWTAuthentication
from estimator.models import Estimation, User
from estimator.services.ai_estimator import generate_ai_estimation
from estimator.services.input_processor import process_project_input


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_estimation(request):
    """
    Create a new estimation for the authenticated user.
    
    Expected JSON:
    {
        "project_type": "AI SaaS Platform",
        "industry": "IT Services",
        "team_size": "5-10",
        "features": [...],
        "team_configuration": {...},
        ... (other input fields)
    }
    
    Returns:
    {
        "message": "Estimation created successfully",
        "estimation_id": "uuid",
        "estimation": {
            "id": "uuid",
            "project_type": "...",
            "industry": "...",
            "confidence_score": 85.5,
            "created_at": "2026-01-29T..."
        },
        "outputs": {...}  # Full AI estimation output
    }
    """
    try:
        user = request.user
        
        # Get input data from request
        input_data = request.data
        
        # Validate required fields
        project_type = input_data.get('project_type', '').strip()
        industry = input_data.get('industry', '').strip()
        
        if not project_type or not industry:
            return Response(
                {'error': 'project_type and industry are required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Process input data (same logic as existing estimate_project view)
        structured_data = process_project_input(input_data)
        
        # Generate AI estimation (reuse existing logic)
        ai_result = generate_ai_estimation(structured_data)
        
        if ai_result.get('error'):
            return Response(
                {'error': 'Estimation generation failed', 'detail': ai_result.get('error')},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        
        # Extract team size from AI result or input
        team_size = ai_result.get('team_size', input_data.get('team_size', 'N/A'))
        confidence_score = ai_result.get('confidence_score', 0.0)
        
        # Create estimation record
        estimation = Estimation.objects.create(
            user=user,
            project_type=project_type,
            industry=industry,
            team_size=str(team_size),
            confidence_score=float(confidence_score),
            status='completed',
            inputs=structured_data,  # Store structured input
            outputs=ai_result  # Store full AI output
        )
        
        return Response(
            {
                'message': 'Estimation created successfully',
                'estimation_id': str(estimation.id),
                'estimation': {
                    'id': str(estimation.id),
                    'project_type': estimation.project_type,
                    'industry': estimation.industry,
                    'team_size': estimation.team_size,
                    'confidence_score': estimation.confidence_score,
                    'status': estimation.status,
                    'created_at': estimation.created_at.isoformat()
                },
                'outputs': ai_result
            },
            status=status.HTTP_201_CREATED
        )
    
    except Exception as e:
        return Response(
            {'error': 'Failed to create estimation', 'detail': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
