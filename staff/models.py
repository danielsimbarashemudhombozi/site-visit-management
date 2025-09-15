from django.db import models
from django.contrib.auth.models import User
from django.core.validators import RegexValidator


class Staff(models.Model):
    ROLE_CHOICES = [
        ('admin', 'Administrator'),
        ('site_inspector', 'Site Inspector'),
        ('manager', 'Manager'),
        ('coordinator', 'Coordinator'),
    ]
    
    user = models.OneToOneField(
        User, 
        on_delete=models.CASCADE,
        help_text="Associated Django user account"
    )
    name = models.CharField(max_length=100, help_text="Full name of the staff member")
    email = models.EmailField(unique=True, help_text="Email address")
    phone = models.CharField(
        max_length=20, 
        blank=True, 
        null=True,
        validators=[RegexValidator(r'^\+?1?\d{9,15}$')],
        help_text="Phone number"
    )
    role = models.CharField(
        max_length=20, 
        choices=ROLE_CHOICES, 
        default='site_inspector',
        help_text="Role of the staff member"
    )
    is_active = models.BooleanField(
        default=True, 
        help_text="Whether the staff member is active"
    )
    department = models.CharField(
        max_length=50, 
        blank=True, 
        null=True,
        help_text="Department or team"
    )
    hire_date = models.DateField(
        blank=True, 
        null=True,
        help_text="Date of hiring"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'Staff Member'
        verbose_name_plural = 'Staff Members'

    def __str__(self):
        return f"{self.name} ({self.role})"

    @property
    def assigned_visits_count(self):
        return self.sitevisit_set.count()

    @property
    def completed_visits_count(self):
        return self.sitevisit_set.filter(status='completed').count()

    def save(self, *args, **kwargs):
        # Sync email with user model
        if self.user:
            self.user.email = self.email
            self.user.first_name = self.name.split(' ')[0] if ' ' in self.name else self.name
            if ' ' in self.name:
                self.user.last_name = ' '.join(self.name.split(' ')[1:])
            self.user.save()
        super().save(*args, **kwargs)