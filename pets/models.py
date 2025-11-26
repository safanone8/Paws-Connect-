from django.db import models
from django.contrib.auth.models import User


class Pet(models.Model):
    SIZE_CHOICES = (
        ("small", "Small (under 25 lbs)"),
        ("medium", "Medium (25-60 lbs)"),
        ("large", "Large (over 60 lbs)"),
    )

    ENERGY_CHOICES = (
        ("low", "Low - Calm and relaxed"),
        ("medium", "Medium - Moderate activity"),
        ("high", "High - Very active"),
    )

    name = models.CharField(max_length=100)
    age = models.IntegerField()
    breed = models.CharField(max_length=100)
    size = models.CharField(
        max_length=10, choices=SIZE_CHOICES, default="medium")
    energy_level = models.CharField(
        max_length=10, choices=ENERGY_CHOICES, default="medium")
    good_with_kids = models.BooleanField(default=True)
    good_with_cats = models.BooleanField(default=True)
    good_with_dogs = models.BooleanField(default=True)
    description = models.TextField()
    photo = models.ImageField(upload_to="pet_photos/")
    location = models.CharField(
        max_length=100, blank=True, help_text="City, State")
    contact_name = models.CharField(max_length=100)
    contact_email = models.EmailField()
    contact_phone = models.CharField(max_length=30, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]  # newest first

    def __str__(self):
        return f"{self.name} ({self.breed})"

    def get_uploader_profile(self):
        """Get the profile of the user who uploaded this pet"""
        try:
            from django.contrib.auth.models import User
            user = User.objects.get(email=self.contact_email)
            return user.profile
        except:
            return None

    def is_shelter_listing(self):
        """Check if this pet was listed by a shelter"""
        profile = self.get_uploader_profile()
        return profile and profile.role == 'shelter'


class PetImage(models.Model):
    """Model storing additional images for a Pet.

    This allows multiple images per `Pet` with optional captions and
    an `order` field to control display ordering. (Committed as part of
    the feature/pet-management task.)
    """

    pet = models.ForeignKey(
        Pet, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField(upload_to="pet_photos/")
    caption = models.CharField(max_length=200, blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return f"{self.pet.name} - Image {self.order}"


class Favorite(models.Model):
    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="favorites")
    pet = models.ForeignKey(Pet, on_delete=models.CASCADE,
                            related_name="favorited_by")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("user", "pet")

    def __str__(self):
        return f"{self.user.username} ♥ {self.pet.name}"
