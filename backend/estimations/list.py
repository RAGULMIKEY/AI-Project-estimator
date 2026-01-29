"""
List Estimations Endpoint
Protected route that returns all estimations for the authenticated user.
"""
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from estimator.models import Estimation


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def list_estimations(request):
    """
    Get all estimations for the authenticated user.
    
    Query Parameters:
    - limit: Maximum number of results (default: 50)
    - offset: Number of results to skip (default: 0)
    
    Returns:
    {
        "estimations": [
            {
                "estimation_id": "uuid",
                "project_type": "...",
                "industry": "...",
                "confidence_score": 85.5,
                "created_at": "2026-01-29T..."
            },
            ...
        ],
        "total": 10,
        "limit": 50,
        "offset": 0
    }
    """
    try:
        user = request.user
        
        # Get pagination parameters
        limit = int(request.query_params.get('limit', 50))
        offset = int(request.query_params.get('offset', 0))
        
        # Validate pagination
        if limit < 1 or limit > 100:
            limit = 50
        if offset < 0:
            offset = 0
        
        # Get user's estimations
        queryset = Estimation.objects.filter(user=user).order_by('-created_at')
        total = queryset.count()
        
        # Apply pagination
        estimations = queryset[offset:offset + limit]
        
        # Format response
        estimations_data = [
            {
                'estimation_id': str(est.id),
                'project_type': est.project_type,
                'industry': est.industry,
                'team_size': est.team_size,
                'confidence_score': est.confidence_score,
                'status': est.status,
                'created_at': est.created_at.isoformat()
            }
            for est in estimations
        ]
        
        return Response(
            {
                'estimations': estimations_data,
                'total': total,
                'limit': limit,
                'offset': offset
            },
            status=status.HTTP_200_OK
        )
    
    except Exception as e:
        return Response(
            {'error': 'Failed to fetch estimations', 'detail': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
