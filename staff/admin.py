from django.contrib import admin
from .models import Staff


@admin.register(Staff)
class StaffAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'role', 'is_active', 'department', 'created_at']
    list_filter = ['role', 'is_active', 'department', 'created_at']
    search_fields = ['name', 'email', 'user__username']
    readonly_fields = ['created_at', 'updated_at']
    list_editable = ['is_active', 'role']
    
    fieldsets = (
        ('User Information', {
            'fields': ('user', 'name', 'email', 'phone')
        }),
        ('Work Information', {
            'fields': ('role', 'department', 'hire_date', 'is_active')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user')