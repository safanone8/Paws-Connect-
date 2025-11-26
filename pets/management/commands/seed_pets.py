import io
import random
from datetime import timedelta

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.utils import timezone
from PIL import Image, ImageDraw, ImageFont

from pets.models import Pet

ANIMAL_DATA = {
    'dogs': [
        "Labrador Retriever", "German Shepherd", "Golden Retriever", "French Bulldog", "Poodle",
        "Beagle", "Rottweiler", "Yorkshire Terrier", "Dachshund", "Siberian Husky",
        "Border Collie", "Boxer", "Great Dane", "Chihuahua", "Shih Tzu", "Boston Terrier",
        "Pomeranian", "Australian Shepherd", "Cocker Spaniel", "Pit Bull", "Jack Russell Terrier"
    ],
    'cats': [
        "Persian Cat", "Maine Coon", "Siamese", "Bengal", "Ragdoll", "British Shorthair",
        "Sphynx", "Abyssinian", "Russian Blue", "Scottish Fold", "American Shorthair",
        "Birman", "Oriental", "Norwegian Forest Cat", "Turkish Angora", "Himalayan"
    ],
    'birds': [
        "African Grey Parrot", "Cockatiel", "Budgerigar", "Canary", "Lovebird",
        "Macaw", "Cockatoo", "Conure", "Amazon Parrot", "Finch"
    ],
    'rabbits': [
        "Holland Lop Rabbit", "Netherland Dwarf Rabbit", "Lionhead Rabbit", "Mini Rex Rabbit",
        "Angora Rabbit", "Dutch Rabbit", "Flemish Giant Rabbit"
    ],
    'other': [
        "Syrian Hamster", "Guinea Pig", "Ferret", "Chinchilla", "Hedgehog"
    ]
}

DOG_NAMES = ["Bella", "Max", "Luna", "Charlie", "Lucy",
             "Cooper", "Daisy", "Buddy", "Rocky", "Sadie"]
CAT_NAMES = ["Whiskers", "Shadow", "Mittens", "Tiger",
             "Smokey", "Princess", "Felix", "Garfield", "Simba", "Cleo"]
BIRD_NAMES = ["Tweety", "Rio", "Sunny", "Kiwi",
              "Rainbow", "Echo", "Sky", "Mango", "Storm", "Jewel"]
RABBIT_NAMES = ["Bunny", "Cotton", "Snowball", "Pepper",
                "Cocoa", "Honey", "Nibbles", "Clover", "Dusty", "Pearl"]
OTHER_NAMES = ["Peanut", "Gizmo", "Squeaky", "Ziggy",
               "Pixel", "Button", "Spike", "Patches", "Tiny", "Marble"]

DESCRIPTIONS = [
    "Friendly and playful companion looking for love.",
    "Calm and gentle, loves cuddles and quiet time.",
    "Energetic and great with kids and other pets.",
    "House-trained, smart, and very well-behaved.",
    "Sweet rescue looking for a forever home.",
    "Loves outdoor activities and playing fetch.",
    "Independent but affectionate when you earn their trust.",
    "Social butterfly who gets along with everyone.",
    "Curious and intelligent, needs mental stimulation.",
    "Loyal companion who will be your best friend."
]

LOCATIONS = [
    "New York, NY", "Los Angeles, CA", "Chicago, IL", "Houston, TX", "Phoenix, AZ",
    "Philadelphia, PA", "San Antonio, TX", "San Diego, CA", "Dallas, TX", "San Jose, CA",
    "Austin, TX", "Jacksonville, FL", "Fort Worth, TX", "Columbus, OH", "Charlotte, NC"
]


class Command(BaseCommand):
    help = "Seed the database with dummy pets and generated images"

    def add_arguments(self, parser):
        parser.add_argument('--count', type=int, default=10,
                            help='Number of pets to create')

    def handle(self, *args, **options):
        count = options['count']
        created = 0

        # Get all possible breeds and names
        all_animals = []
        for animal_type, breeds in ANIMAL_DATA.items():
            for breed in breeds:
                all_animals.append((animal_type, breed))

        name_mapping = {
            'dogs': DOG_NAMES,
            'cats': CAT_NAMES,
            'birds': BIRD_NAMES,
            'rabbits': RABBIT_NAMES,
            'other': OTHER_NAMES
        }

        for i in range(count):
            # Pick random animal type and breed
            animal_type, breed = random.choice(all_animals)
            name = random.choice(name_mapping[animal_type])
            age = random.randint(1, 14)
            desc = random.choice(DESCRIPTIONS)
            location = random.choice(LOCATIONS)

            # Set size and energy based on animal type
            if animal_type == 'dogs':
                if any(word in breed.lower() for word in ['chihuahua', 'yorkshire', 'pomeranian']):
                    size = 'small'
                elif any(word in breed.lower() for word in ['great dane', 'german shepherd', 'rottweiler']):
                    size = 'large'
                else:
                    size = 'medium'
                energy_level = random.choice(['medium', 'high'])
            elif animal_type == 'cats':
                size = random.choice(['small', 'medium'])
                energy_level = random.choice(['low', 'medium'])
            else:  # birds, rabbits, other
                size = 'small'
                energy_level = random.choice(['low', 'medium'])

            pet = Pet(
                name=name,
                age=age,
                breed=breed,
                size=size,
                energy_level=energy_level,
                good_with_kids=random.choice([True, False]),
                good_with_cats=random.choice([True, False]),
                good_with_dogs=random.choice([True, False]),
                location=location,
                description=desc,
                contact_name="Shelter Team",
                contact_email="shelter@example.com",
                contact_phone="+1-555-0100",
                created_at=timezone.now() - timedelta(days=random.randint(0, 60))
            )

            # Generate a simple placeholder image with PIL
            colors = {
                # brown tones
                'dogs': [(139, 69, 19), (222, 184, 135), (160, 82, 45)],
                # gray/cream tones
                'cats': [(105, 105, 105), (192, 192, 192), (255, 228, 196)],
                # bright colors
                'birds': [(255, 140, 0), (50, 205, 50), (30, 144, 255)],
                # light tones
                'rabbits': [(255, 255, 255), (245, 245, 220), (210, 180, 140)],
                # golden tones
                'other': [(218, 165, 32), (244, 164, 96), (210, 105, 30)]
            }

            color = random.choice(colors.get(animal_type, [(128, 128, 128)]))
            img = Image.new('RGB', (800, 800), color=color)
            d = ImageDraw.Draw(img)

            # Add some simple shapes to make it more interesting
            for _ in range(3):
                x1, y1 = random.randint(0, 400), random.randint(0, 400)
                x2, y2 = x1 + \
                    random.randint(50, 200), y1 + random.randint(50, 200)
                shape_color = tuple(
                    max(0, c + random.randint(-50, 50)) for c in color)
                d.ellipse([x1, y1, x2, y2], fill=shape_color)

            text = f"{name}\n{breed}"
            try:
                font = ImageFont.load_default()
            except Exception:
                font = None
            d.multiline_text((40, 40), text, fill=(
                255, 255, 255), font=font, spacing=6)

            buffer = io.BytesIO()
            img.save(buffer, format='JPEG', quality=85)
            buffer.seek(0)
            pet.photo.save(f"{name.lower()}_{animal_type}_{i}.jpg",
                           ContentFile(buffer.read()), save=False)

            pet.save()
            created += 1

        self.stdout.write(self.style.SUCCESS(
            f"Created {created} pet(s) with diverse animal types."))
        self.stdout.write(self.style.SUCCESS(
            "Try searching for 'dog', 'cat', 'bird', 'rabbit', or specific breeds!"))
