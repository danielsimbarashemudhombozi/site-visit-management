from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from drf_yasg.utils import swagger_auto_schema

from .models import Staff
from .serializers import StaffSerializer, StaffCreateSerializer, StaffUpdateSerializer


class StaffViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing staff members.
    
    Provides CRUD operations for staff including:
    - List all staff with filtering and search
    - Create new staff members (with user account)
    - Retrieve, update, delete individual staff members
    - Get staff statistics
    """
    queryset = Staff.objects.select_related('user').all()
    serializer_class = StaffSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['role', 'is_active', 'department']
    search_fields = ['name', 'email', 'user__username']
    ordering_fields = ['name', 'role', 'created_at', 'updated_at']
    ordering = ['name']

    def get_serializer_class(self):
        if self.action == 'create':
            return StaffCreateSerializer
        elif self.action in ['update', 'partial_update']:
            return StaffUpdateSerializer
        return StaffSerializer

    @action(detail=True, methods=['get'])
    def site_visits(self, request, pk=None):
        """
        Get all site visits assigned to a specific staff member.
        """
        staff = self.get_object()
        site_visits = staff.sitevisit_set.all()
        
        from sitevisits.serializers import SiteVisitSerializer
        serializer = SiteVisitSerializer(site_visits, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """
        Get overall staff statistics.
        """
        total_staff = Staff.objects.count()
        active_staff = Staff.objects.filter(is_active=True).count()
        roles_breakdown = {}
        
        for role_code, role_name in Staff.ROLE_CHOICES:
            roles_breakdown[role_name] = Staff.objects.filter(role=role_code).count()
        
        return Response({
            'total_staff': total_staff,
            'active_staff': active_staff,
            'inactive_staff': total_staff - active_staff,
            'roles_breakdown': roles_breakdown
        })

    @swagger_auto_schema(
        method='post',
        responses={
            200: 'Staff member deactivated successfully',
            404: 'Staff member not found'
        }
    )
    @action(detail=True, methods=['post'])
    def deactivate(self, request, pk=None):
        """
        Deactivate a staff member.
        """
        staff = self.get_object()
        staff.is_active = False
        staff.user.is_active = False
        staff.save()
        staff.user.save()
        
        return Response({'message': 'Staff member deactivated successfully'})

    @swagger_auto_schema(
        method='post',
        responses={
            200: 'Staff member activated successfully',
            404: 'Staff member not found'
        }
    )
    @action(detail=True, methods=['post'])
    def activate(self, request, pk=None):
        """
        Activate a staff member.
        """
        staff = self.get_object()
        staff.is_active = True
        staff.user.is_active = True
        staff.save()
        staff.user.save()
        
        return Response({'message': 'Staff member activated successfully'})