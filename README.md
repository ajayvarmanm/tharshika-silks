# Tharshika Silks

A Django-powered silk saree and clothing storefront project.

## Project overview

Tharshika Silks is a web storefront built with Django. The current source includes product collections, product detail pages, categories, offers, combo listings, testimonials, store settings, and Django admin management.

## Technology

- Python
- Django
- SQLite for local development (current repository configuration)
- HTML, CSS and JavaScript
- Pillow for image handling

## Main application structure

```text
tharshika_silks/
  settings.py
  urls.py
  wsgi.py
store/
templates/
static/
media/
manage.py
requirements.txt
```

## Local setup

1. Clone the repository:
   ```bash
   git clone https://github.com/ajayvarmanm/tharshika-silks.git
   cd tharshika-silks
   ```

2. Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   ```

   Windows PowerShell:
   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

   macOS/Linux:
   ```bash
   source .venv/bin/activate
   ```

3. Install dependencies:
   ```bash
   python -m pip install -r requirements.txt
   ```

4. Create a local `.env` file and set a unique Django secret key. Do not commit this file.
   ```env
   DJANGO_SECRET_KEY=replace-with-a-long-random-secret
   DEBUG=True
   ```

5. Apply migrations and run the development server:
   ```bash
   python manage.py migrate
   python manage.py runserver
   ```

## Security and configuration notes

- Never commit `.env`, secret keys, credentials, or production database files.
- The local SQLite database and uploaded media are environment/data assets, not source-code dependencies.
- Before production deployment, configure `DEBUG=False`, `ALLOWED_HOSTS`, a production database, static-file handling, media storage, HTTPS/security settings, and environment variables.
- The production deployment instructions will be added after the deployment configuration is tested.

## Deployment

Production deployment is planned with Render. The deployment URL and production-specific setup will be documented after the service is configured and verified.

## Project status

The repository contains the Django storefront source. Production deployment and final verification are separate steps.

## License

No open-source license has been specified. All rights remain with the project owner unless a license is added.
