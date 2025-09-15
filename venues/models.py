from django.db import models
from django.core.validators import RegexValidator


class Venue(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending Review'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('needs_revisit', 'Needs Revisit'),
    ]
    
    name = models.CharField(max_length=200, help_text="Name of the venue")
    location = models.TextField(help_text="Full address or location details")
    status = models.CharField(
        max_length=20, 
        choices=STATUS_CHOICES, 
        default='pending',
        help_text="Current status of the venue"
    )
    details = models.TextField(
        blank=True, 
        null=True,
        help_text="Additional details about the venue"
    )
    contact_person = models.CharField(
        max_length=100, 
        blank=True, 
        null=True,
        help_text="Contact person at the venue"
    )
    contact_phone = models.CharField(
        max_length=20, 
        blank=True, 
        null=True,
        validators=[RegexValidator(r'^\+?1?\d{9,15}$')],
        help_text="Contact phone number"
    )
    contact_email = models.EmailField(
        blank=True, 
        null=True,
        help_text="Contact email address"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} - {self.location}"

    @property
    def latest_site_visit(self):
        return self.sitevisit_set.first()