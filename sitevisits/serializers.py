from rest_framework import serializers
from .models import SiteVisit, SiteVisitPhoto
from venues.serializers import VenueSerializer
from staff.serializers import StaffSerializer


class SiteVisitPhotoSerializer(serializers.ModelSerializer):
    class Meta:
        model = SiteVisitPhoto
        fields = ['id', 'photo', 'caption', 'uploaded_at']


class SiteVisitSerializer(serializers.ModelSerializer):
    venue = VenueSerializer(read_only=True)
    assigned_staff = StaffSerializer(read_only=True)
    additional_photos = SiteVisitPhotoSerializer(many=True, read_only=True)
    checklist_completion_percentage = serializers.ReadOnlyField()
    is_overdue = serializers.ReadOnlyField()
    
    class Meta:
        model = SiteVisit
        fields = [
            'id', 'venue', 'assigned_staff', 'status',
            'power_available', 'internet_available', 'pa_system_available',
            'accessibility_compliant', 'parking_available', 'capacity',
            'photos', 'notes', 'scheduled_date', 'completed_date',
            'additional_photos', 'checklist_completion_percentage', 
            'is_overdue', 'created_at', 'updated_at'
        ]
        read_only_fields = ['completed_date', 'created_at', 'updated_at']


class SiteVisitCreateSerializer(serializers.ModelSerializer):
    venue_id = serializers.IntegerField()
    assigned_staff_id = serializers.IntegerField(required=False, allow_null=True)
    
    class Meta:
        model = SiteVisit
        fields = [
            'venue_id', 'assigned_staff_id', 'scheduled_date', 'notes'
        ]

    def validate_venue_id(self, value):
        from venues.models import Venue
        try:
            venue = Venue.objects.get(id=value)
            return value
        except Venue.DoesNotExist:
            raise serializers.ValidationError("Venue not found.")

    def validate_assigned_staff_id(self, value):
        if value is not None:
            from staff.models import Staff
            try:
                staff = Staff.objects.get(id=value, is_active=True)
                return value
            except Staff.DoesNotExist:
                raise serializers.ValidationError("Staff member not found or inactive.")
        return value

    def create(self, validated_data):
        venue_id = validated_data.pop('venue_id')
        assigned_staff_id = validated_data.pop('assigned_staff_id', None)
        
        from venues.models import Venue
        from staff.models import Staff
        
        venue = Venue.objects.get(id=venue_id)
        assigned_staff = None
        if assigned_staff_id:
            assigned_staff = Staff.objects.get(id=assigned_staff_id)
        
        site_visit = SiteVisit.objects.create(
            venue=venue,
            assigned_staff=assigned_staff,
            **validated_data
        )
        return site_visit


class SiteVisitUpdateSerializer(serializers.ModelSerializer):
    assigned_staff_id = serializers.IntegerField(required=False, allow_null=True)
    
    class Meta:
        model = SiteVisit
        fields = [
            'assigned_staff_id', 'status', 'scheduled_date',
            'power_available', 'internet_available', 'pa_system_available',
            'accessibility_compliant', 'parking_available', 'capacity',
            'photos', 'notes'
        ]

    def validate_assigned_staff_id(self, value):
        if value is not None:
            from staff.models import Staff
            try:
                staff = Staff.objects.get(id=value, is_active=True)
                return value
            except Staff.DoesNotExist:
                raise serializers.ValidationError("Staff member not found or inactive.")
        return value

    def update(self, instance, validated_data):
        assigned_staff_id = validated_data.pop('assigned_staff_id', None)
        
        if assigned_staff_id is not None:
            if assigned_staff_id:
                from staff.models import Staff
                assigned_staff = Staff.objects.get(id=assigned_staff_id)
                instance.assigned_staff = assigned_staff
            else:
                instance.assigned_staff = None
        
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        
        instance.save()
        return instance


class SiteVisitChecklistSerializer(serializers.ModelSerializer):
    """Serializer for checklist form completion by staff"""
    class Meta:
        model = SiteVisit
        fields = [
            'power_available', 'internet_available', 'pa_system_available',
            'accessibility_compliant', 'parking_available', 'capacity',
            'photos', 'notes'
        ]

    def update(self, instance, validated_data):
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        
        # Mark as completed if all required fields are filled
        if all([
            instance.power_available is not None,
            instance.internet_available is not None,
            instance.pa_system_available is not None,
        ]):
            instance.status = 'completed'
        
        instance.save()
        return instance