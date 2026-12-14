# Django E-Commerce Website

A beginner-friendly e-commerce project built with **Python, Django, HTML, CSS and JavaScript**.

## Features

- Product catalogue and product detail pages
- Product search
- User registration, login and logout (Django authentication)
- Session-based shopping cart
- Add, update and remove cart items
- Server-side stock and price validation
- Checkout that creates an order and order items
- Order history for signed-in users
- Django admin for managing products and orders
- SQLite database for local development

> This starter project does not include a real payment gateway. Orders are created with a `Pending` payment status. Do not describe online payments as implemented unless you integrate and test a payment provider.

## Requirements

- Python 3.10 or newer
- pip

## Run locally

1. Extract the ZIP and open a terminal in the project folder.
2. Create and activate a virtual environment:

   **Windows**
   ```bash
   py -m venv .venv
   .venv\Scripts\activate
   ```

   **macOS/Linux**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Create the database tables:

   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

5. Create an admin account:

   ```bash
   python manage.py createsuperuser
   ```

6. Start the development server:

   ```bash
   python manage.py runserver
   ```

7. Visit:
   - Website: http://127.0.0.1:8000/
   - Admin: http://127.0.0.1:8000/admin/

## Add products

Sign in to `/admin/` using your superuser account. Add products with a name, description, price, stock quantity and optional image URL. Products marked as active appear in the catalogue.

## Main project structure

```text
django_ecommerce_github/
├── manage.py
├── requirements.txt
├── README.md
├── shopsite/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
└── store/
    ├── admin.py
    ├── apps.py
    ├── cart.py
    ├── forms.py
    ├── models.py
    ├── urls.py
    ├── views.py
    ├── migrations/
    ├── templates/
    │   ├── base.html
    │   └── store/
    └── static/
        └── store/
            ├── css/style.css
            └── js/main.js
```

## Important implementation notes

- Product prices are read from the database on the server. The browser is not trusted to submit prices.
- Django CSRF protection is enabled; all POST forms include `{% csrf_token %}`.
- The cart is stored in the user's Django session. This keeps the example simple; a production application may use persistent cart models.
- SQLite is configured for local development. For production, configure PostgreSQL or another supported production database.
- Before deployment, set `DEBUG=False`, use a secret key from environment variables, configure `ALLOWED_HOSTS`, HTTPS, static/media storage, backups and production database credentials.
- The included Django development server is not suitable for production hosting.

## Suggested GitHub upload

Create a new empty repository on GitHub, then run these commands in this project directory:

```bash
git init
git add .
git commit -m "Initial Django e-commerce project"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git
git push -u origin main
```

Replace the remote URL with your own repository URL. Never upload passwords, secret keys, virtual environments or `db.sqlite3`.
