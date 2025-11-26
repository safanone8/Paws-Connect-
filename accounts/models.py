from django.db import models
from django.contrib.auth.models import User


class PublicShelter(models.Model):
    """Public shelter information for map display"""
    name = models.CharField(max_length=200)
    address = models.TextField()
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=50)
    zip_code = models.CharField(max_length=20, blank=True)
    phone = models.CharField(max_length=50, blank=True)
    email = models.EmailField(blank=True)
    website = models.URLField(blank=True)
    latitude = models.DecimalField(
        max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(
        max_digits=9, decimal_places=6, null=True, blank=True)
    is_registered = models.BooleanField(
        default=False, help_text="Is this shelter registered as a user?")

    class Meta:
        ordering = ['state', 'city', 'name']

    def __str__(self):
        return f"{self.name} - {self.city}, {self.state}"


class Profile(models.Model):
    ROLE_CHOICES = (
        ("user", "Adopter/User"),
        ("shelter", "Shelter"),
    )

    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name="profile")
    role = models.CharField(
        max_length=20, choices=ROLE_CHOICES, default="user")
    shelter_name = models.CharField(max_length=150, blank=True)
    phone = models.CharField(max_length=50, blank=True)

    # Location fields for shelters
    address = models.TextField(
        blank=True, help_text="Full address of the shelter")
    latitude = models.DecimalField(
        max_digits=9, decimal_places=6, null=True, blank=True,
        help_text="Latitude coordinate"
    )
    longitude = models.DecimalField(
        max_digits=9, decimal_places=6, null=True, blank=True,
        help_text="Longitude coordinate"
    )

    def __str__(self):
        return f"{self.user.username} ({self.role})"
