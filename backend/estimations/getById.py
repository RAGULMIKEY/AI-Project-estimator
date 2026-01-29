"""
Get Estimation by ID Endpoint
Public read-only endpoint for fetching estimation by ID (for shareable links).
"""
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from estimator.models import Estimation
import uuid


@api_view(['GET'])
def get_estimation_by_id(request, estimation_id):
    """
    Get estimation by ID (public read-only access).
    
    URL: /api/estimations/getById/{estimation_id}
    
    Returns:
    {
        "estimation": {
            "id": "uuid",
            "project_type": "...",
            "industry": "...",
            "team_size": "...",
            "confidence_score": 85.5,
            "status": "completed",
            "inputs": {...},
            "outputs": {...},
            "created_at": "2026-01-29T..."
        }
    }
    """
    try:
        # Validate UUID format
        try:
            uuid.UUID(str(estimation_id))
        except ValueError:
            return Response(
                {'error': 'Invalid estimation ID format'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Get estimation
        try:
            estimation = Estimation.objects.get(id=estimation_id)
        except Estimation.DoesNotExist:
            return Response(
                {'error': 'Estimation not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Return full estimation data
        return Response(
            {
                'estimation': {
                    'id': str(estimation.id),
                    'project_type': estimation.project_type,
                    'industry': estimation.industry,
                    'team_size': estimation.team_size,
                    'confidence_score': estimation.confidence_score,
                    'status': estimation.status,
                    'inputs': estimation.inputs,
                    'outputs': estimation.outputs,
                    'created_at': estimation.created_at.isoformat()
                }
            },
            status=status.HTTP_200_OK
        )
    
    except Exception as e:
        return Response(
            {'error': 'Failed to fetch estimation', 'detail': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
