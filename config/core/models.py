from django.db import models
from django.contrib.auth.models import User

# This allows you to manage Adsterra ads directly from the Django Admin Panel (/admin)
class AdBanner(models.Model):
    LOCATION_CHOICES = [
        ('header', 'Header'),
        ('footer', 'Footer'),
        ('sidebar', 'Sidebar'),
    ]
    title = models.CharField(max_length=100)
    location = models.CharField(max_length=20, choices=LOCATION_CHOICES)
    adsterra_code = models.TextField(help_text="Paste the Adsterra HTML/JS script here")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} ({self.location})"

# Optional: Track user history if they are logged in
class UserProcessedImage(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    original_filename = models.CharField(max_length=255)
    processed_at = models.DateTimeField(auto_now_add=True)