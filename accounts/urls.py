from django.urls import path
from .views import (
    signup_user, signup_shelter, SignInView, SignOutView,
    profile_view, change_password, find_shelters, shelter_locations_api
)

urlpatterns = [
    path('login/', SignInView.as_view(), name='login'),
    path('logout/', SignOutView.as_view(), name='logout'),
    path('signup/user/', signup_user, name='signup_user'),
    path('signup/shelter/', signup_shelter, name='signup_shelter'),
    path('profile/', profile_view, name='profile'),
    path('profile/change-password/', change_password, name='change_password'),
    path('find-shelters/', find_shelters, name='find_shelters'),
    path('api/shelter-locations/', shelter_locations_api,
         name='shelter_locations_api'),
]
