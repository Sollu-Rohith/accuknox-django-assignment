from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# Local demonstration project only.
SECRET_KEY = "django-insecure-local-assignment-demo"
DEBUG = True
ALLOWED_HOSTS = []

INSTALLED_APPS = ["demonstrations.apps.DemonstrationsConfig"]
ROOT_URLCONF = "assignment.urls"
WSGI_APPLICATION = "assignment.wsgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
