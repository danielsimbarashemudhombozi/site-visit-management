from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
from django.utils import timezone

from .models import SiteVisit
from .serializers import (
    SiteVisitSerializer, SiteVisitCreateSerializer, 
    SiteVisitUpdateSerializer, SiteVisitChecklistSerializer
)


class SiteVisitViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing site visits.
    
    Provides CRUD operations for site visits including:
    - List all site visits with filtering and search
    - Create new site visits and assign to staff
    - Update visit status and checklist
    - Complete checklist form (for staff)
    - Get statistics and reports
    """
    queryset = SiteVisit.objects.select_related('venue', 'assigned_staff').all()
    serializer_class = SiteVisitSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = [
        'status', 'venue__status', 'assigned_staff__role',
        'power_available', 'internet_available', 'pa_system_available'
    ]
    search_fields = [
        'venue__name', 'venue__location', 'assigned_staff__name', 'notes'
    ]
    ordering_fields = [
        'created_at', 'updated_at', 'scheduled_date', 'completed_date'
    ]
    ordering = ['-created_at']

    def get_serializer_class(self):
        if self.action == 'create':
            return SiteVisitCreateSerializer
        elif self.action in ['update', 'partial_update']:
            return SiteVisitUpdateSerializer
        elif self.action == 'complete_checklist':
            return SiteVisitChecklistSerializer
        return SiteVisitSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        
        # Filter by assigned staff if requested
        staff_id = self.request.query_params.get('my_visits')
        if staff_id:
            try:
                from staff.models import Staff
                staff = Staff.objects.get(user=self.request.user)
                queryset = queryset.filter(assigned_staff=staff)
            except Staff.DoesNotExist:
                pass
        
        # Filter by date range
        date_from = self.request.query_params.get('date_from')
        date_to = self.request.query_params.get('date_to')
        
        if date_from:
            queryset = queryset.filter(created_at__gte=date_from)
        if date_to:
            queryset = queryset.filter(created_at__lte=date_to)
        
        return queryset

    @swagger_auto_schema(
        method='post',
        request_body=SiteVisitChecklistSerializer,
        responses={
            200: SiteVisitSerializer,
            400: 'Invalid data',
            404: 'Site visit not found'
        }
    )
    @action(detail=True, methods=['post'])
    def complete_checklist(self, request, pk=None):
        """
        Complete the checklist for a site visit.
        This endpoint is typically used by staff members via the form link.
        """
        site_visit = self.get_object()
        
        # Check if the requesting user is the assigned staff
        try:
            from staff.models import Staff
            requesting_staff = Staff.objects.get(user=request.user)
            if site_visit.assigned_staff != requesting_staff:
                return Response(
                    {'error': 'You are not assigned to this site visit'},
                    status=status.HTTP_403_FORBIDDEN
                )
        except Staff.DoesNotExist:
            return Response(
                {'error': 'Only staff members can complete checklists'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        serializer = SiteVisitChecklistSerializer(site_visit, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(SiteVisitSerializer(site_visit).data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['get'])
    def form(self, request, pk=None):
        """
        Get the checklist form for a site visit.
        This provides the form structure for staff to complete.
        """
        site_visit = self.get_object()
        
        form_data = {
            'site_visit_id': site_visit.id,
            'venue': {
                'name': site_visit.venue.name,
                'location': site_visit.venue.location,
            },
            'assigned_staff': site_visit.assigned_staff.name if site_visit.assigned_staff else None,
            'current_status': site_visit.status,
            'checklist': {
                'power_available': site_visit.power_available,
                'internet_available': site_visit.internet_available,
                'pa_system_available': site_visit.pa_system_available,
                'accessibility_compliant': site_visit.accessibility_compliant,
                'parking_available': site_visit.parking_available,
                'capacity': site_visit.capacity,
                'notes': site_visit.notes,
            }
        }
        
        return Response(form_data)

    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """
        Get overall site visit statistics.
        """
        total_visits = SiteVisit.objects.count()
        status_breakdown = {}
        
        for status_code, status_name in SiteVisit.STATUS_CHOICES:
            status_breakdown[status_name] = SiteVisit.objects.filter(status=status_code).count()
        
        # Overdue visits
        overdue_visits = SiteVisit.objects.filter(
            scheduled_date__lt=timezone.now(),
            status__in=['assigned', 'in_progress']
        ).count()
        
        # Completion rate
        completed_visits = SiteVisit.objects.filter(status='completed').count()
        completion_rate = (completed_visits / total_visits * 100) if total_visits > 0 else 0
        
        return Response({
            'total_visits': total_visits,
            'completed_visits': completed_visits,
            'overdue_visits': overdue_visits,
            'completion_rate': round(completion_rate, 2),
            'status_breakdown': status_breakdown
        })

    @swagger_auto_schema(
        method='post',
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                'visit_ids': openapi.Schema(
                    type=openapi.TYPE_ARRAY,
                    items=openapi.Schema(type=openapi.TYPE_INTEGER),
                ),
                'staff_id': openapi.Schema(type=openapi.TYPE_INTEGER)
            }
        )
    )
    @action(detail=False, methods=['post'])
    def bulk_assign(self, request):
        """
        Bulk assign site visits to a staff member.
        """
        visit_ids = request.data.get('visit_ids', [])
        staff_id = request.data.get('staff_id')
        
        if not visit_ids or not staff_id:
            return Response(
                {'error': 'visit_ids and staff_id are required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            from staff.models import Staff
            staff = Staff.objects.get(id=staff_id, is_active=True)
        except Staff.DoesNotExist:
            return Response(
                {'error': 'Staff member not found or inactive'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        updated_count = SiteVisit.objects.filter(
            id__in=visit_ids,
            status='assigned'
        ).update(assigned_staff=staff)
        
        return Response({
            'message': f'Successfully assigned {updated_count} visits to {staff.name}',
            'updated_count': updated_count
        })

    @action(detail=False, methods=['get'])
    def my_visits(self, request):
        """
        Get site visits assigned to the requesting staff member.
        """
        try:
            from staff.models import Staff
            staff = Staff.objects.get(user=request.user)
            my_visits = SiteVisit.objects.filter(assigned_staff=staff)
            serializer = SiteVisitSerializer(my_visits, many=True)
            return Response(serializer.data)
        except Staff.DoesNotExist:
            return Response(
                {'error': 'Staff profile not found'},
                status=status.HTTP_404_NOT_FOUND
            )