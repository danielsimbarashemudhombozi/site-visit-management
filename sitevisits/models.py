from django.db import models
from django.core.mail import send_mail
from django.conf import settings
from venues.models import Venue
from staff.models import Staff


class SiteVisit(models.Model):
    STATUS_CHOICES = [
        ('assigned', 'Assigned'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('rejected', 'Rejected'),
        ('cancelled', 'Cancelled'),
    ]
    
    venue = models.ForeignKey(
        Venue, 
        on_delete=models.CASCADE,
        help_text="Venue to be visited"
    )
    assigned_staff = models.ForeignKey(
        Staff, 
        on_delete=models.SET_NULL,
        null=True, blank=True,
        help_text="Staff member assigned to this visit"
    )
    status = models.CharField(
        max_length=20, 
        choices=STATUS_CHOICES, 
        default='assigned',
        help_text="Current status of the site visit"
    )
    
    # Checklist fields
    power_available = models.BooleanField(
        default=False, 
        help_text="Is power available at the venue?"
    )
    internet_available = models.BooleanField(
        default=False, 
        help_text="Is internet connection available?"
    )
    pa_system_available = models.BooleanField(
        default=False, 
        help_text="Is PA system available?"
    )
    
    # Additional fields
    photos = models.ImageField(
        upload_to='site_visit_photos/', 
        blank=True, 
        null=True,
        help_text="Photos taken during the visit"
    )
    notes = models.TextField(
        blank=True, 
        null=True,
        help_text="Additional notes from the visit"
    )
    
    # Detailed checklist
    accessibility_compliant = models.BooleanField(
        default=False,
        help_text="Is the venue accessibility compliant?"
    )
    parking_available = models.BooleanField(
        default=False,
        help_text="Is parking available?"
    )
    capacity = models.IntegerField(
        blank=True, 
        null=True,
        help_text="Maximum capacity of the venue"
    )
    
    # Visit scheduling
    scheduled_date = models.DateTimeField(
        blank=True, 
        null=True,
        help_text="Scheduled date and time for the visit"
    )
    completed_date = models.DateTimeField(
        blank=True, 
        null=True,
        help_text="Date and time when the visit was completed"
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Site Visit'
        verbose_name_plural = 'Site Visits'

    def __str__(self):
        return f"Visit to {self.venue.name} - {self.status}"

    @property
    def checklist_completion_percentage(self):
        """Calculate the completion percentage of the checklist"""
        checklist_fields = [
            'power_available', 'internet_available', 'pa_system_available',
            'accessibility_compliant', 'parking_available'
        ]
        completed_items = sum([
            1 for field in checklist_fields if getattr(self, field)
        ])
        return (completed_items / len(checklist_fields)) * 100 if checklist_fields else 0

    @property
    def is_overdue(self):
        """Check if the visit is overdue"""
        if self.scheduled_date and self.status in ['assigned', 'in_progress']:
            from django.utils import timezone
            return timezone.now() > self.scheduled_date
        return False

    def send_assignment_email(self):
        """Send email notification to assigned staff"""
        if self.assigned_staff and self.assigned_staff.email:
            subject = f"New Site Visit Assignment: {self.venue.name}"
            message = f"""
            Dear {self.assigned_staff.name},
            
            You have been assigned a new site visit:
            
            Venue: {self.venue.name}
            Location: {self.venue.location}
            Scheduled Date: {self.scheduled_date if self.scheduled_date else 'To be scheduled'}
            
            Please log in to the system to access the checklist form and complete the visit.
            
            Form Link: {settings.BASE_URL}/api/sitevisits/{self.id}/form/
            
            Best regards,
            Site Visit Manager System
            """
            
            try:
                send_mail(
                    subject,
                    message,
                    settings.EMAIL_HOST_USER,
                    [self.assigned_staff.email],
                    fail_silently=False,
                )
                return True
            except Exception as e:
                print(f"Failed to send email: {e}")
                return False
        return False

    def save(self, *args, **kwargs):
        # Auto-set completed_date when status changes to completed
        if self.status == 'completed' and not self.completed_date:
            from django.utils import timezone
            self.completed_date = timezone.now()
        
        # Update venue status based on visit completion
        if self.status == 'completed':
            # Logic to update venue status based on checklist
            if all([
                self.power_available,
                self.internet_available,
                self.pa_system_available,
                self.accessibility_compliant,
                self.parking_available
            ]):
                self.venue.status = 'approved'
            else:
                self.venue.status = 'needs_revisit'
            self.venue.save()
        
        is_new = self.pk is None
        super().save(*args, **kwargs)
        
        # Send email notification for new assignments
        if is_new and self.assigned_staff:
            self.send_assignment_email()


class SiteVisitPhoto(models.Model):
    """Additional photos for site visits"""
    site_visit = models.ForeignKey(
        SiteVisit, 
        on_delete=models.CASCADE,
        related_name='additional_photos'
    )
    photo = models.ImageField(upload_to='site_visit_photos/')
    caption = models.CharField(max_length=200, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Photo for {self.site_visit}"