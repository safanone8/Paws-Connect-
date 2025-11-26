"""URL routes for pet-related views.

Minor comment added as part of feature/pet-management commits.
"""

from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('browse/', views.browse_pets, name='browse_pets'),
    path('pets/<int:id>/', views.pet_detail, name='pet_detail'),
    path('upload/', views.upload_pet, name='upload_pet'),
    path('favorites/', views.favorites_list, name='favorites_list'),
    path('manage-pets/', views.manage_pets, name='manage_pets'),
    path('pets/<int:pet_id>/edit/', views.edit_pet, name='edit_pet'),
    path('pets/<int:pet_id>/delete/', views.delete_pet, name='delete_pet'),
    path('pets/<int:pet_id>/toggle-favorite/',
         views.toggle_favorite, name='toggle_favorite'),
]
