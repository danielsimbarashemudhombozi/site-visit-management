from rest_framework import serializers
from .models import Venue


class VenueSerializer(serializers.ModelSerializer):
    latest_site_visit = serializers.SerializerMethodField()
    
    class Meta:
        model = Venue
        fields = [
            'id', 'name', 'location', 'status', 'details',
            'contact_person', 'contact_phone', 'contact_email',
            'created_at', 'updated_at', 'latest_site_visit'
        ]
        read_only_fields = ['created_at', 'updated_at']

    def get_latest_site_visit(self, obj):
        latest_visit = obj.latest_site_visit
        if latest_visit:
            return {
                'id': latest_visit.id,
                'status': latest_visit.status,
                'assigned_staff': latest_visit.assigned_staff.name if latest_visit.assigned_staff else None,
                'created_at': latest_visit.created_at
            }
        return None


class VenueCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Venue
        fields = [
            'name', 'location', 'details',
            'contact_person', 'contact_phone', 'contact_email'
        ]

    def validate_name(self, value):
        if len(value.strip()) < 3:
            raise serializers.ValidationError("Venue name must be at least 3 characters long.")
        return value.strip()

    def validate_location(self, value):
        if len(value.strip()) < 10:
            raise serializers.ValidationError("Location must be at least 10 characters long.")
        return value.strip()