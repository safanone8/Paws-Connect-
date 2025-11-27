from django.contrib import admin

from .models import Pet


@admin.register(Pet)
class PetAdmin(admin.ModelAdmin):
	list_display = ("id", "name", "breed", "age", "created_at")
	search_fields = ("name", "breed", "description")
	list_filter = ("breed", "created_at")
