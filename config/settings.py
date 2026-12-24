"""Local experiments with a disposable SQLite test database."""
from pathlib import Path
from secrets import token_urlsafe

SECRET_KEY = token_urlsafe(48)
INSTALLED_APPS = ["proofs.apps.ProofsConfig"]
ROOT_URLCONF = "config.urls"
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": Path(__file__).resolve().parent.parent / "db.sqlite3",
    }
}
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
