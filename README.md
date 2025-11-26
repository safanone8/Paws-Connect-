# Pet Adoption (Django)

A minimal Django project for a Pet Adoption website with photo uploads, search, and a grid feed.

## Features

- Upload pets with photo and contact info (no auth needed)
- Feed (home) shows newest first with 6-per-page pagination
- Search by name or breed
- Pet detail page exposes contact info directly
- Bootstrap (CDN) styling
- MEDIA configured for image uploads

## Quickstart

1. Create venv and install deps

```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1; python -m pip install --upgrade pip; pip install -r requirements.txt
```

2. Run migrations

```powershell
python manage.py migrate
```

3. Start dev server

```powershell
python manage.py runserver
```

- Home: http://127.0.0.1:8000/
- Upload: http://127.0.0.1:8000/upload/
- Detail: http://127.0.0.1:8000/pets/<id>/

## Admin (optional)

Create a superuser to manage pets via admin at /admin/

```powershell
python manage.py createsuperuser
```

## Notes

- Uploaded images are saved under `media/pet_photos/`
- For production, configure STATIC/MEDIA hosting and DEBUG/ALLOWED_HOSTS
