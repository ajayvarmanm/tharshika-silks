# Tharshika Silks

A Django-based storefront project for Tharshika Silks, with a customer-facing catalogue and a staff dashboard.

## Features in the current source

### Storefront
- Home page with featured categories, products, offers, combos, and testimonials
- Product collections with text search, category and fabric filters, and sorting
- Product detail pages and similar-product suggestions
- Offers and combo listings
- Gallery and contact pages

### Staff dashboard
- Dashboard login and profile/security pages
- Product and category management
- Offer, combo, and testimonial management
- Gallery banner management
- Store information and dashboard permission management

## Tech stack

- Python
- Django
- SQLite for local development in the current settings
- HTML, CSS, and JavaScript
- Pillow for image handling

## Repository structure

```text
tharshika_silks/
  settings.py
  urls.py
  asgi.py
  wsgi.py
dashboard/
store/
  migrations/
templates/
  dashboard/
  store/
static/
  dashboard/
  store/
manage.py
requirements.txt
```

## Run locally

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

4. Create your local environment file:

   ```bash
   cp .env.example .env
   ```

   On Windows PowerShell, use `Copy-Item .env.example .env`. Replace the placeholder `DJANGO_SECRET_KEY` with a new random secret. Never commit `.env`.

5. Apply migrations and start Django:

   ```bash
   python manage.py migrate
   python manage.py runserver
   ```

6. Open `http://127.0.0.1:8000/` in your browser.

## Media and database files

The repository intentionally excludes the local SQLite database, uploaded media, environment secrets, and virtual environments. These files may contain private user information or environment-specific data. For a deployment, configure a production database and a persistent media-storage service separately.

## Deployment

Render deployment configuration and production-specific instructions will be documented after the deployment setup has been tested. Do not use the local development settings as production settings.

## Security notes

- Keep `.env`, passwords, API keys, secret keys, and database backups out of Git.
- Use a fresh production `DJANGO_SECRET_KEY` and set `DEBUG=False` in production.
- Configure production `ALLOWED_HOSTS`, CSRF trusted origins, HTTPS, database, static files, and media storage before deployment.

## License

No open-source license has been added. All rights remain with the project owner unless a license is specified.
