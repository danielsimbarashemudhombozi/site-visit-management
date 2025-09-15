from django.contrib import admin
from .models import SiteVisit, SiteVisitPhoto


class SiteVisitPhotoInline(admin.TabularInline):
    model = SiteVisitPhoto
    extra = 1


@admin.register(SiteVisit)
class SiteVisitAdmin(admin.ModelAdmin):
    list_display = [
        'venue', 'assigned_staff', 'status', 'scheduled_date', 
        'checklist_completion_percentage', 'is_overdue', 'created_at'
    ]
    list_filter = [
        'status', 'venue__status', 'assigned_staff__role',
        'power_available', 'internet_available', 'pa_system_available',
        'scheduled_date', 'created_at'
    ]
    search_fields = [
        'venue__name', 'venue__location', 'assigned_staff__name', 'notes'
    ]
    readonly_fields = [
        'checklist_completion_percentage', 'is_overdue', 'created_at', 'updated_at'
    ]
    list_editable = ['status', 'assigned_staff']
    date_hierarchy = 'created_at'
    inlines = [SiteVisitPhotoInline]
    
    fieldsets = (
        ('Visit Information', {
            'fields': ('venue', 'assigned_staff', 'status', 'scheduled_date', 'completed_date')
        }),
        ('Checklist', {
            'fields': (
                'power_available', 'internet_available', 'pa_system_available',
                'accessibility_compliant', 'parking_available', 'capacity'
            )
        }),
        ('Additional Information', {
            'fields': ('photos', 'notes')
        }),
        ('Statistics', {
            'fields': ('checklist_completion_percentage', 'is_overdue'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('venue', 'assigned_staff')
    
    actions = ['mark_as_completed', 'send_reminder_emails']
    
    def mark_as_completed(self, request, queryset):
        updated = queryset.update(status='completed')
        self.message_user(request, f'{updated} site visits marked as completed.')
    mark_as_completed.short_description = 'Mark selected visits as completed'
    
    def send_reminder_emails(self, request, queryset):
        count = 0
        for visit in queryset.filter(assigned_staff__isnull=False):
            if visit.send_assignment_email():
                count += 1
        self.message_user(request, f'Reminder emails sent for {count} site visits.')
    send_reminder_emails.short_description = 'Send reminder emails'


@admin.register(SiteVisitPhoto)
class SiteVisitPhotoAdmin(admin.ModelAdmin):
    list_display = ['site_visit', 'caption', 'uploaded_at']
    list_filter = ['uploaded_at']
    search_fields = ['site_visit__venue__name', 'caption']