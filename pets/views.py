from django.shortcuts import render, get_object_or_404, redirect
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
import re

from .models import Pet, Favorite
from .forms import PetForm


def detect_animal_type(query):
    """
    Detect animal type from search query and return appropriate breed filters.
    Returns a Q object for filtering or None if no animal type detected.
    """
    if not query:
        return None

    query_lower = query.lower().strip()

    # Define animal type mappings with common breeds
    animal_types = {
        'dog': [
            'golden retriever', 'labrador', 'german shepherd', 'bulldog', 'beagle',
            'poodle', 'rottweiler', 'yorkshire terrier', 'dachshund', 'siberian husky',
            'boxer', 'great dane', 'chihuahua', 'shih tzu', 'boston terrier',
            'pomeranian', 'australian shepherd', 'border collie', 'cocker spaniel',
            'french bulldog', 'mastiff', 'pit bull', 'doberman', 'schnauzer',
            'jack russell', 'corgi', 'saint bernard', 'akita', 'pug', 'maltese',
            'retriever', 'shepherd', 'terrier', 'spaniel', 'hound', 'collie'
        ],
        'cat': [
            'persian', 'siamese', 'maine coon', 'ragdoll', 'british shorthair',
            'abyssinian', 'russian blue', 'bengal', 'american shorthair', 'scottish fold',
            'sphynx', 'birman', 'oriental', 'himalayan', 'manx', 'norwegian forest',
            'turkish angora', 'exotic shorthair', 'burmese', 'tonkinese',
            'balinese', 'egyptian mau', 'bombay', 'cornish rex', 'devon rex',
            'savannah', 'munchkin', 'siberian', 'ragamuffin', 'selkirk rex'
        ],
        'bird': [
            'parrot', 'canary', 'budgie', 'cockatiel', 'finch', 'lovebird',
            'macaw', 'cockatoo', 'parakeet', 'conure', 'amazon', 'african grey'
        ],
        'rabbit': [
            'holland lop', 'netherland dwarf', 'lionhead', 'mini rex', 'angora',
            'flemish giant', 'dutch', 'new zealand', 'californian', 'himalayan'
        ],
        'hamster': [
            'syrian', 'dwarf', 'chinese', 'roborovski', 'campbell', 'winter white'
        ],
        'guinea pig': [
            'american', 'peruvian', 'silkie', 'teddy', 'coronet', 'texel'
        ]
    }

    # Check for direct animal type mentions
    for animal_type in animal_types.keys():
        if animal_type in query_lower:
            breed_filters = Q()
            for breed in animal_types[animal_type]:
                breed_filters |= Q(breed__icontains=breed)
            return breed_filters

    # Check for breed matches that indicate animal type
    for animal_type, breeds in animal_types.items():
        for breed in breeds:
            if breed in query_lower:
                breed_filters = Q()
                for related_breed in breeds:
                    breed_filters |= Q(breed__icontains=related_breed)
                return breed_filters

    return None


def home(request):
    """Homepage view with basic information sections only"""
    return render(request, "home.html")


def browse_pets(request):
    """Dedicated pets browsing page with search and filtering"""
    pets = Pet.objects.all()

    # Get search parameters directly from request.GET
    query = request.GET.get("query", "").strip()
    age_min = request.GET.get("age_min", "")
    age_max = request.GET.get("age_max", "")
    breed = request.GET.get("breed", "").strip()
    size = request.GET.get("size", "")
    energy_level = request.GET.get("energy_level", "")
    good_with_kids = request.GET.get("good_with_kids")
    good_with_cats = request.GET.get("good_with_cats")
    good_with_dogs = request.GET.get("good_with_dogs")
    location = request.GET.get("location", "").strip()

    # Apply search filters with enhanced animal type detection
    if query:
        # Check for animal type detection first
        animal_type_filter = detect_animal_type(query)
        if animal_type_filter:
            # If we detect an animal type, use breed-based filtering for that type
            pets = pets.filter(animal_type_filter)
        else:
            # Standard search in name, breed, and description
            pets = pets.filter(Q(name__icontains=query) | Q(
                breed__icontains=query) | Q(description__icontains=query))

    # Age filters
    if age_min:
        try:
            pets = pets.filter(age__gte=int(age_min))
        except ValueError:
            pass
    if age_max:
        try:
            pets = pets.filter(age__lte=int(age_max))
        except ValueError:
            pass

    # Other filters
    if breed:
        pets = pets.filter(breed__icontains=breed)
    if size:
        pets = pets.filter(size=size)
    if energy_level:
        pets = pets.filter(energy_level=energy_level)
    if good_with_kids:
        pets = pets.filter(good_with_kids=True)
    if good_with_cats:
        pets = pets.filter(good_with_cats=True)
    if good_with_dogs:
        pets = pets.filter(good_with_dogs=True)
    if location:
        pets = pets.filter(location__icontains=location)

    # Get user favorites if logged in
    user_favorites = set()
    if request.user.is_authenticated:
        user_favorites = set(Favorite.objects.filter(
            user=request.user).values_list('pet_id', flat=True))

    # Calculate statistics for the page header
    total_count = Pet.objects.count()

    # Count dogs using breed filters
    dog_filter = detect_animal_type('dog')
    if dog_filter:
        dog_count = Pet.objects.filter(dog_filter).count()
    else:
        dog_count = Pet.objects.filter(breed__icontains='dog').count()

    # Count cats using breed filters
    cat_filter = detect_animal_type('cat')
    if cat_filter:
        cat_count = Pet.objects.filter(cat_filter).count()
    else:
        cat_count = Pet.objects.filter(breed__icontains='cat').count()

    other_count = total_count - dog_count - cat_count

    paginator = Paginator(pets, 12)  # More pets per page for browse view
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(request, "pets/browse.html", {
        "page_obj": page_obj,
        "user_favorites": user_favorites,
        "total_count": total_count,
        "dog_count": dog_count,
        "cat_count": cat_count,
        "other_count": other_count,
    })


def pet_detail(request, id: int):
    pet = get_object_or_404(Pet, id=id)
    is_favorite = False
    if request.user.is_authenticated:
        is_favorite = Favorite.objects.filter(
            user=request.user, pet=pet).exists()

    return render(request, "pet_detail.html", {
        "pet": pet,
        "is_favorite": is_favorite
    })


def upload_pet(request):
    if request.method == "POST":
        form = PetForm(request.POST, request.FILES)
        if form.is_valid():
            pet = form.save()
            return redirect("pet_detail", id=pet.id)
    else:
        form = PetForm()

    return render(request, "upload.html", {"form": form})


@login_required
@require_POST
def toggle_favorite(request, pet_id):
    pet = get_object_or_404(Pet, id=pet_id)
    favorite, created = Favorite.objects.get_or_create(
        user=request.user, pet=pet)

    if not created:
        favorite.delete()
        is_favorite = False
    else:
        is_favorite = True

    if request.headers.get('Content-Type') == 'application/json':
        return JsonResponse({
            'is_favorite': is_favorite,
            'favorites_count': Favorite.objects.filter(pet=pet).count()
        })

    return redirect('pet_detail', id=pet_id)


@login_required
def favorites_list(request):
    favorites = Favorite.objects.filter(
        user=request.user).select_related('pet').order_by('-created_at')
    paginator = Paginator(favorites, 6)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(request, "favorites.html", {"page_obj": page_obj})


@login_required
def manage_pets(request):
    """View for users to manage their uploaded pets.

    This view renders a paginated list of pets uploaded by the current
    user (identified by contact email). Small docstring addition for
    the feature/pet-management commit.
    """
    user_pets = Pet.objects.filter(
        contact_email=request.user.email).order_by('-created_at')
    paginator = Paginator(user_pets, 10)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(request, "pets/manage_pets.html", {"page_obj": page_obj})


@login_required
def edit_pet(request, pet_id):
    """Edit a pet listing.

    Only the uploader (matching `contact_email`) may edit the pet.
    Minor docstring expanded for the feature/pet-management commit.
    """
    pet = get_object_or_404(Pet, id=pet_id)

    # Only allow editing if the user is the one who uploaded it
    if pet.contact_email != request.user.email:
        return redirect('manage_pets')

    if request.method == "POST":
        form = PetForm(request.POST, request.FILES, instance=pet)
        if form.is_valid():
            form.save()
            return redirect('manage_pets')
    else:
        form = PetForm(instance=pet)

    return render(request, "pets/edit_pet.html", {"form": form, "pet": pet})


@login_required
@require_POST
def delete_pet(request, pet_id):
    """Delete a pet listing.

    Only the uploader (matching `contact_email`) may delete the pet.
    This function is intentionally POST-only. Small docstring note
    for the feature/pet-management commit.
    """
    pet = get_object_or_404(Pet, id=pet_id)

    # Only allow deletion if the user is the one who uploaded it
    if pet.contact_email == request.user.email:
        pet.delete()

    return redirect('manage_pets')
