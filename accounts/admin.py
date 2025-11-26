from django.contrib import admin
from .models import Profile, PublicShelter


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "role", "shelter_name",
                    "phone", "latitude", "longitude")
    list_filter = ("role",)
    search_fields = ("user__username", "shelter_name", "phone")


@admin.register(PublicShelter)
class PublicShelterAdmin(admin.ModelAdmin):
    list_display = ('name', 'city', 'state', 'phone',
                    'is_registered', 'latitude', 'longitude')
    list_filter = ('state', 'is_registered')
    search_fields = ('name', 'city', 'address', 'email')
    ordering = ('state', 'city', 'name')
