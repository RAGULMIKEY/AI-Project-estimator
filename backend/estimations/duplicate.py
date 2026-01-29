"""
Duplicate Estimation Endpoint
Protected route that duplicates an existing estimation for the authenticated user.
"""
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from estimator.models import Estimation
from estimator.services.ai_estimator import generate_ai_estimation
from estimator.services.input_processor import process_project_input
import uuid


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def duplicate_estimation(request):
    """
    Duplicate an existing estimation.
    Creates a new estimation with the same input data.
    
    Expected JSON:
    {
        "estimation_id": "uuid"
    }
    
    Returns:
    {
        "message": "Estimation duplicated successfully",
        "original_estimation_id": "uuid",
        "new_estimation_id": "uuid",
        "estimation": {
            "id": "uuid",
            "project_type": "...",
            "industry": "...",
            "confidence_score": 85.5,
            "created_at": "2026-01-29T..."
        }
    }
    """
    try:
        user = request.user
        estimation_id = request.data.get('estimation_id')
        
        # Validate estimation_id
        if not estimation_id:
            return Response(
                {'error': 'estimation_id is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Validate UUID format
        try:
            uuid.UUID(str(estimation_id))
        except ValueError:
            return Response(
                {'error': 'Invalid estimation ID format'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Get original estimation
        try:
            original_estimation = Estimation.objects.get(id=estimation_id, user=user)
        except Estimation.DoesNotExist:
            return Response(
                {'error': 'Estimation not found or access denied'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Get input data from original estimation
        input_data = original_estimation.inputs
        
        # Regenerate AI estimation (to get fresh results)
        ai_result = generate_ai_estimation(input_data)
        
        if ai_result.get('error'):
            return Response(
                {'error': 'Estimation generation failed', 'detail': ai_result.get('error')},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        
        # Extract values
        team_size = ai_result.get('team_size', original_estimation.team_size)
        confidence_score = ai_result.get('confidence_score', original_estimation.confidence_score)
        
        # Create new estimation with same input data
        new_estimation = Estimation.objects.create(
            user=user,
            project_type=original_estimation.project_type,
            industry=original_estimation.industry,
            team_size=str(team_size),
            confidence_score=float(confidence_score),
            status='completed',
            inputs=input_data,  # Same input data
            outputs=ai_result  # Fresh AI output
        )
        
        return Response(
            {
                'message': 'Estimation duplicated successfully',
                'original_estimation_id': str(original_estimation.id),
                'new_estimation_id': str(new_estimation.id),
                'estimation': {
                    'id': str(new_estimation.id),
                    'project_type': new_estimation.project_type,
                    'industry': new_estimation.industry,
                    'team_size': new_estimation.team_size,
                    'confidence_score': new_estimation.confidence_score,
                    'status': new_estimation.status,
                    'created_at': new_estimation.created_at.isoformat()
                }
            },
            status=status.HTTP_201_CREATED
        )
    
    except Exception as e:
        return Response(
            {'error': 'Failed to duplicate estimation', 'detail': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
