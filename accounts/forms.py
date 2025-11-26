from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm, PasswordChangeForm as DjangoPasswordChangeForm
from django.contrib.auth.models import User
from .models import Profile


class UserSignupForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        if commit:
            user.save()
        return user


class ShelterSignupForm(UserCreationForm):
    email = forms.EmailField(required=True)
    shelter_name = forms.CharField(max_length=150)
    phone = forms.CharField(max_length=50, required=False)

    class Meta:
        model = User
        fields = ("username", "email", "password1",
                  "password2", "shelter_name", "phone")

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        if commit:
            user.save()
            # The signal will create a profile with role "user", so we need to update it
            try:
                profile = user.profile
                profile.role = "shelter"
                profile.shelter_name = self.cleaned_data["shelter_name"]
                profile.phone = self.cleaned_data.get("phone", "")
                profile.save()
            except Profile.DoesNotExist:
                # Fallback if signal didn't work
                Profile.objects.create(
                    user=user,
                    role="shelter",
                    shelter_name=self.cleaned_data["shelter_name"],
                    phone=self.cleaned_data.get("phone", "")
                )
        return user

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for _, field in self.fields.items():
            css = field.widget.attrs.get("class", "")
            field.widget.attrs["class"] = (css + " form-control").strip()
        # Better placeholders
        placeholders = {
            "username": "Choose a username",
            "email": "you@shelter.org",
            "password1": "Create a password",
            "password2": "Confirm password",
            "shelter_name": "Shelter name",
            "phone": "Contact phone (optional)",
        }
        for name, text in placeholders.items():
            if name in self.fields:
                self.fields[name].widget.attrs.setdefault("placeholder", text)


class _BootstrapUserCreation(UserCreationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for _, field in self.fields.items():
            css = field.widget.attrs.get("class", "")
            field.widget.attrs["class"] = (css + " form-control").strip()
        placeholders = {
            "username": "Choose a username",
            "email": "you@example.com",
            "password1": "Create a password",
            "password2": "Confirm password",
        }
        for name, text in placeholders.items():
            if name in self.fields:
                self.fields[name].widget.attrs.setdefault("placeholder", text)


# Re-bind to use the bootstrap mixin for UserSignup as well
UserSignupForm.__bases__ = (_BootstrapUserCreation,)


class AuthForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            css = field.widget.attrs.get("class", "")
            field.widget.attrs["class"] = (css + " form-control").strip()
        self.fields["username"].widget.attrs.setdefault(
            "placeholder", "Username")
        self.fields["password"].widget.attrs.setdefault(
            "placeholder", "Password")


class UserProfileForm(forms.ModelForm):
    first_name = forms.CharField(max_length=30, required=False)
    last_name = forms.CharField(max_length=30, required=False)
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'email')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            css = field.widget.attrs.get("class", "")
            field.widget.attrs["class"] = (css + " form-control").strip()

        # Set placeholders
        placeholders = {
            "first_name": "Your first name",
            "last_name": "Your last name",
            "email": "your.email@example.com",
        }
        for name, text in placeholders.items():
            if name in self.fields:
                self.fields[name].widget.attrs.setdefault("placeholder", text)


class ProfileInfoForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ('shelter_name', 'phone', 'address', 'latitude', 'longitude')
        widgets = {
            'address': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            css = field.widget.attrs.get("class", "")
            field.widget.attrs["class"] = (css + " form-control").strip()

        # Set placeholders
        placeholders = {
            "shelter_name": "Enter shelter name (if applicable)",
            "phone": "Your contact phone number",
            "address": "Full shelter address",
            "latitude": "Latitude (will be auto-filled from address)",
            "longitude": "Longitude (will be auto-filled from address)",
        }
        for name, text in placeholders.items():
            if name in self.fields:
                self.fields[name].widget.attrs.setdefault("placeholder", text)

        # Make fields not required for regular users
        self.fields['shelter_name'].required = False
        self.fields['phone'].required = False
        self.fields['address'].required = False
        self.fields['latitude'].required = False
        self.fields['longitude'].required = False

        # Add help text for location fields
        self.fields['latitude'].help_text = "You can use a geocoding service to get coordinates"
        self.fields['longitude'].help_text = "You can use a geocoding service to get coordinates"


class PasswordChangeForm(DjangoPasswordChangeForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Add Bootstrap classes and placeholders
        for name, field in self.fields.items():
            css = field.widget.attrs.get("class", "")
            field.widget.attrs["class"] = (css + " form-control").strip()

        # Set placeholders
        self.fields['old_password'].widget.attrs.setdefault(
            'placeholder', 'Current password')
        self.fields['new_password1'].widget.attrs.setdefault(
            'placeholder', 'New password')
        self.fields['new_password2'].widget.attrs.setdefault(
            'placeholder', 'Confirm new password')

        # Update labels to match our template
        self.fields['old_password'].label = 'Current Password'
        self.fields['new_password1'].label = 'New Password'
        self.fields['new_password2'].label = 'Confirm New Password'
