# Django Project Setup

This is a basic guide to set up and run the Django project.

## Installation

1. **Install required packages**:

```bash
## Installation
pip install django pillow
# If needed, use a longer timeout for installation
pip install --default-timeout=1000 django pillow
## Create database migrations:
python manage.py makemigrations
## Apply migrations to the database:
python manage.py migrate
## Create a superuser (admin account):
python manage.py createsuperuser
## Run the development server:
python manage.py runserver

## Existing admin
## Admin username: Admin
## Admin email: admin@gmail.com
## Admin password: admin@123

