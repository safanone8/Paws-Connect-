from django.contrib.auth import login, update_session_auth_hash
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.urls import reverse_lazy
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Q
from .forms import UserSignupForm, ShelterSignupForm, AuthForm, UserProfileForm, ProfileInfoForm, PasswordChangeForm
from .models import Profile, PublicShelter
from pets.models import Pet
import math


def signup_user(request):
    if request.method == "POST":
        form = UserSignupForm(request.POST)
        if form.is_valid():
            try:
                user = form.save()
                # Profile will be created automatically by the signal
                login(request, user)
                return redirect("home")
            except Exception as e:
                form.add_error(None, f"Error creating account: {str(e)}")
    else:
        form = UserSignupForm()
    return render(request, "registration/signup_user.html", {"form": form})


def signup_shelter(request):
    if request.method == "POST":
        form = ShelterSignupForm(request.POST)
        if form.is_valid():
            try:
                user = form.save()
                login(request, user)
                return redirect("home")
            except Exception as e:
                form.add_error(None, f"Error creating account: {str(e)}")
    else:
        form = ShelterSignupForm()
    return render(request, "registration/signup_shelter.html", {"form": form})


class SignInView(LoginView):
    template_name = "registration/login.html"
    redirect_authenticated_user = True
    authentication_form = AuthForm

    def form_valid(self, form):
        # Handle remember-me: if unchecked, expire at browser close
        remember = self.request.POST.get("remember")
        if not remember:
            # Session expires when browser closes
            self.request.session.set_expiry(0)
        return super().form_valid(form)


class SignOutView(LogoutView):
    next_page = reverse_lazy("home")


@login_required
def profile_view(request):
    """View and edit user profile information"""
    user = request.user
    profile, created = Profile.objects.get_or_create(user=user)

    # Lightweight stats for profile header/cards
    favorites_count = request.user.favorites.count(
    ) if hasattr(request.user, 'favorites') else 0
    pets_listed_count = 0
    if profile.role == 'shelter':
        # We don't have an owner field; use contact_email as proxy for this user
        pets_listed_count = Pet.objects.filter(
            contact_email=user.email).count()

    if request.method == 'POST':
        user_form = UserProfileForm(request.POST, instance=user)
        profile_form = ProfileInfoForm(request.POST, instance=profile)

        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(
                request, 'Your profile has been updated successfully!')
            return redirect('profile')
    else:
        user_form = UserProfileForm(instance=user)
        profile_form = ProfileInfoForm(instance=profile)

    return render(request, 'accounts/profile.html', {
        'user_form': user_form,
        'profile_form': profile_form,
        'profile': profile,
        'favorites_count': favorites_count,
        'pets_listed_count': pets_listed_count,
    })


@login_required
def change_password(request):
    """Change user password"""
    if request.method == 'POST':
        form = PasswordChangeForm(user=request.user, data=request.POST)
        if form.is_valid():
            user = form.save()
            # Keep user logged in after password change
            update_session_auth_hash(request, user)
            messages.success(
                request, 'Your password has been changed successfully!')
            return redirect('profile')
    else:
        form = PasswordChangeForm(user=request.user)

    return render(request, 'accounts/change_password.html', {'form': form})


def calculate_distance(lat1, lon1, lat2, lon2):
    """
    Calculate distance between two points using Haversine formula
    Returns distance in kilometers
    """
    R = 6371  # Earth's radius in kilometers

    lat1_rad = math.radians(lat1)
    lat2_rad = math.radians(lat2)
    delta_lat = math.radians(lat2 - lat1)
    delta_lon = math.radians(lon2 - lon1)

    a = math.sin(delta_lat/2)**2 + math.cos(lat1_rad) * \
        math.cos(lat2_rad) * math.sin(delta_lon/2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))

    return R * c


def find_shelters(request):
    """Display map with nearby shelters"""
    return render(request, 'accounts/find_shelters.html')


def shelter_locations_api(request):
    """API endpoint to return shelter locations as JSON"""
    user_lat = request.GET.get('lat')
    user_lng = request.GET.get('lng')
    radius = float(request.GET.get('radius', 50))  # Default 50km radius

    shelters_data = []

    # Get registered shelter users with location data
    registered_shelters = Profile.objects.filter(
        role='shelter',
        latitude__isnull=False,
        longitude__isnull=False
    ).select_related('user')

    for profile in registered_shelters:
        shelter_info = {
            'name': profile.shelter_name or profile.user.username,
            'address': profile.address,
            'phone': profile.phone,
            'email': profile.user.email,
            'latitude': float(profile.latitude),
            'longitude': float(profile.longitude),
            'type': 'registered',
            'user_id': profile.user.id,
        }

        # Calculate distance if user location provided
        if user_lat and user_lng:
            distance = calculate_distance(
                float(user_lat), float(user_lng),
                float(profile.latitude), float(profile.longitude)
            )
            if distance <= radius:
                shelter_info['distance'] = round(distance, 2)
                shelters_data.append(shelter_info)
        else:
            shelters_data.append(shelter_info)

    # Get public shelters (from database)
    public_shelters = PublicShelter.objects.filter(
        latitude__isnull=False,
        longitude__isnull=False
    )

    for shelter in public_shelters:
        shelter_info = {
            'name': shelter.name,
            'address': f"{shelter.address}, {shelter.city}, {shelter.state} {shelter.zip_code}",
            'phone': shelter.phone,
            'email': shelter.email,
            'website': shelter.website,
            'latitude': float(shelter.latitude),
            'longitude': float(shelter.longitude),
            'type': 'public',
            'city': shelter.city,
            'state': shelter.state,
        }

        # Calculate distance if user location provided
        if user_lat and user_lng:
            distance = calculate_distance(
                float(user_lat), float(user_lng),
                float(shelter.latitude), float(shelter.longitude)
            )
            if distance <= radius:
                shelter_info['distance'] = round(distance, 2)
                shelters_data.append(shelter_info)
        else:
            shelters_data.append(shelter_info)

    # Sort by distance if available
    if user_lat and user_lng:
        shelters_data.sort(key=lambda x: x.get('distance', float('inf')))

    return JsonResponse({'shelters': shelters_data})
