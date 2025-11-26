from django.core.management.base import BaseCommand
from accounts.models import PublicShelter


class Command(BaseCommand):
    help = 'Remove US shelters and add Windsor, Ontario shelters'

    def handle(self, *args, **kwargs):
        # Delete all US shelters (those without Canadian provinces in state field)
        canadian_provinces = [
            'British Columbia', 'Alberta', 'Saskatchewan', 'Manitoba',
            'Ontario', 'Quebec', 'New Brunswick', 'Nova Scotia',
            'Prince Edward Island', 'Newfoundland and Labrador',
            'Northwest Territories', 'Yukon', 'Nunavut'
        ]

        us_shelters = PublicShelter.objects.exclude(
            state__in=canadian_provinces)
        us_count = us_shelters.count()
        us_shelters.delete()
        self.stdout.write(self.style.SUCCESS(
            f'Deleted {us_count} US shelters'))

        # Add Windsor, Ontario shelters
        windsor_shelters = [
            {
                'name': 'Windsor/Essex County Humane Society',
                'address': '1375 Provincial Road',
                'city': 'Windsor',
                'state': 'Ontario',
                'zip_code': 'N8W 5C9',
                'phone': '519-966-5751',
                'email': 'info@windsorhumane.org',
                'website': 'https://www.windsorhumane.org',
                'latitude': 42.2808,
                'longitude': -83.0140,
            },
            {
                'name': 'Humane Society of Windsor-Essex',
                'address': '1575 McDougall Street',
                'city': 'Windsor',
                'state': 'Ontario',
                'zip_code': 'N8X 3M9',
                'phone': '519-966-5751',
                'email': 'contact@hswe.ca',
                'website': 'https://www.hswe.ca',
                'latitude': 42.3149,
                'longitude': -83.0364,
            },
            {
                'name': 'Windsor Animal Services',
                'address': '1575 McDougall Street',
                'city': 'Windsor',
                'state': 'Ontario',
                'zip_code': 'N8X 3M9',
                'phone': '311',
                'email': 'animalservices@citywindsor.ca',
                'website': 'https://www.citywindsor.ca',
                'latitude': 42.3149,
                'longitude': -83.0364,
            },
            {
                'name': 'No Dog Left Behind Rescue',
                'address': '1690 Manning Road',
                'city': 'Tecumseh',
                'state': 'Ontario',
                'zip_code': 'N8N 2L9',
                'phone': '519-979-2287',
                'email': 'info@nodogleftbehind.ca',
                'website': 'https://www.nodogleftbehind.ca',
                'latitude': 42.3383,
                'longitude': -82.9062,
            },
            {
                'name': 'Humane Society of Leamington & Essex',
                'address': '195 Robson Road',
                'city': 'Leamington',
                'state': 'Ontario',
                'zip_code': 'N8H 5C8',
                'phone': '519-326-4647',
                'email': 'info@leamingtonhumane.com',
                'website': 'https://www.leamingtonhumane.com',
                'latitude': 42.0532,
                'longitude': -82.5998,
            },
        ]

        created_count = 0
        for shelter_data in windsor_shelters:
            shelter, created = PublicShelter.objects.update_or_create(
                name=shelter_data['name'],
                city=shelter_data['city'],
                defaults=shelter_data
            )
            if created:
                created_count += 1
                self.stdout.write(self.style.SUCCESS(
                    f'Created: {shelter.name} - {shelter.city}, {shelter.state}'))

        self.stdout.write(self.style.SUCCESS(
            f'\nAdded {created_count} Windsor area shelters'))
        self.stdout.write(self.style.SUCCESS(
            f'Total Canadian shelters in database: {PublicShelter.objects.count()}'))
