from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Staff


class StaffSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)
    assigned_visits_count = serializers.ReadOnlyField()
    completed_visits_count = serializers.ReadOnlyField()
    
    class Meta:
        model = Staff
        fields = [
            'id', 'username', 'name', 'email', 'phone', 'role', 
            'is_active', 'department', 'hire_date', 
            'assigned_visits_count', 'completed_visits_count',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']


class StaffCreateSerializer(serializers.ModelSerializer):
    username = serializers.CharField(write_only=True)
    password = serializers.CharField(write_only=True, min_length=8)
    confirm_password = serializers.CharField(write_only=True)
    
    class Meta:
        model = Staff
        fields = [
            'username', 'password', 'confirm_password',
            'name', 'email', 'phone', 'role', 
            'department', 'hire_date'
        ]

    def validate(self, attrs):
        if attrs['password'] != attrs['confirm_password']:
            raise serializers.ValidationError("Passwords do not match.")
        return attrs

    def validate_username(self, value):
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError("Username already exists.")
        return value

    def validate_email(self, value):
        if Staff.objects.filter(email=value).exists():
            raise serializers.ValidationError("Email already exists.")
        return value

    def create(self, validated_data):
        username = validated_data.pop('username')
        password = validated_data.pop('password')
        validated_data.pop('confirm_password')
        
        # Create user
        user = User.objects.create_user(
            username=username,
            email=validated_data['email'],
            password=password,
            first_name=validated_data['name'].split(' ')[0] if ' ' in validated_data['name'] else validated_data['name'],
            last_name=' '.join(validated_data['name'].split(' ')[1:]) if ' ' in validated_data['name'] else ''
        )
        
        # Create staff
        staff = Staff.objects.create(user=user, **validated_data)
        return staff


class StaffUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Staff
        fields = [
            'name', 'email', 'phone', 'role', 
            'is_active', 'department', 'hire_date'
        ]

    def validate_email(self, value):
        if Staff.objects.filter(email=value).exclude(pk=self.instance.pk).exists():
            raise serializers.ValidationError("Email already exists.")
        return value