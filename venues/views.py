from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

from .models import Venue
from .serializers import VenueSerializer, VenueCreateSerializer


class VenueViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing venues.
    
    Provides CRUD operations for venues including:
    - List all venues with filtering and search
    - Create new venues
    - Retrieve, update, delete individual venues
    - Bulk status updates
    """
    queryset = Venue.objects.all()
    serializer_class = VenueSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'created_at']
    search_fields = ['name', 'location', 'contact_person']
    ordering_fields = ['name', 'status', 'created_at', 'updated_at']
    ordering = ['-created_at']

    def get_serializer_class(self):
        if self.action == 'create':
            return VenueCreateSerializer
        return VenueSerializer

    @swagger_auto_schema(
        method='post',
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                'venue_ids': openapi.Schema(
                    type=openapi.TYPE_ARRAY,
                    items=openapi.Schema(type=openapi.TYPE_INTEGER),
                    description='List of venue IDs to update'
                ),
                'status': openapi.Schema(
                    type=openapi.TYPE_STRING,
                    enum=['pending', 'approved', 'rejected', 'needs_revisit'],
                    description='New status to apply'
                )
            },
            required=['venue_ids', 'status']
        ),
        responses={
            200: openapi.Response(
                description='Status updated successfully',
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        'message': openapi.Schema(type=openapi.TYPE_STRING),
                        'updated_count': openapi.Schema(type=openapi.TYPE_INTEGER)
                    }
                )
            )
        }
    )
    @action(detail=False, methods=['post'])
    def bulk_status_update(self, request):
        """
        Bulk update status for multiple venues.
        """
        venue_ids = request.data.get('venue_ids', [])
        new_status = request.data.get('status')
        
        if not venue_ids:
            return Response(
                {'error': 'venue_ids is required'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if new_status not in dict(Venue.STATUS_CHOICES):
            return Response(
                {'error': 'Invalid status'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        updated_count = Venue.objects.filter(id__in=venue_ids).update(status=new_status)
        
        return Response({
            'message': f'Successfully updated {updated_count} venues',
            'updated_count': updated_count
        })

    @action(detail=True, methods=['get'])
    def site_visits(self, request, pk=None):
        """
        Get all site visits for a specific venue.
        """
        venue = self.get_object()
        site_visits = venue.sitevisit_set.all()
        
        from sitevisits.serializers import SiteVisitSerializer
        serializer = SiteVisitSerializer(site_visits, many=True)
        return Response(serializer.data)