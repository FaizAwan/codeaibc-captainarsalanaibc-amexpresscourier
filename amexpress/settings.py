"""
Django settings for the AM Express project.

All secrets and connection details come from environment variables
(see .env.example). Never hard-code credentials here.

Database strategy:
- If DATABASE_URL is set and a PostgreSQL driver is installed, PostgreSQL is used.
- Otherwise (e.g. the hosted preview, which has no PostgreSQL server or driver),
  the project falls back to SQLite so every page still works.
"""
from pathlib import Path
import os

# ------------------------------------------------------------------ paths
BASE_DIR = Path(__file__).resolve().parent.parent

# ------------------------------------------------------------------ helpers
def env_bool(name, default="False"):
    """Read a boolean from an environment variable."""
    return os.environ.get(name, default).strip().lower() in ("1", "true", "yes", "on")


def env_int(name, default):
    """Read an integer from an environment variable."""
    try:
        return int(os.environ.get(name, default))
    except (TypeError, ValueError):
        return default


# ------------------------------------------------------------------ core
SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-insecure-key-change-me")
DEBUG = env_bool("DEBUG", "True")
ALLOWED_HOSTS = [h.strip() for h in os.environ.get("ALLOWED_HOSTS", "*").split(",") if h.strip()]

# ------------------------------------------------------------------ apps
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # project apps
    "accounts",
    "core",
    "courier",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    # blocks tenant access when the subscription is inactive/expired
    "core.middleware.SubscriptionGateMiddleware",
]

ROOT_URLCONF = "amexpress.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                # site-wide brand variables
                "core.context_processors.brand",
            ],
        },
    },
]

WSGI_APPLICATION = "amexpress.wsgi.application"

# ------------------------------------------------------------------ database
def _postgres_available():
    """True if a PostgreSQL driver (psycopg 3 or psycopg2) can be imported."""
    try:
        import psycopg  # noqa: F401
        return True
    except ImportError:
        try:
            import psycopg2  # noqa: F401
            return True
        except ImportError:
            return False


DATABASE_URL = os.environ.get("DATABASE_URL", "")

if DATABASE_URL.startswith("postgres") and _postgres_available():
    import dj_database_url

    DATABASES = {"default": dj_database_url.parse(DATABASE_URL, conn_max_age=600)}
else:
    # Preview / local fallback: SQLite needs no driver and no server.
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }

# ------------------------------------------------------------------ auth
AUTH_USER_MODEL = "accounts.User"

LOGIN_URL = "accounts:login"
LOGIN_REDIRECT_URL = "dashboard"
LOGOUT_REDIRECT_URL = "core:home"

# ------------------------------------------------------------------ i18n
LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Karachi"
USE_I18N = True
USE_TZ = True

# ------------------------------------------------------------------ static / media
STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"] if (BASE_DIR / "static").exists() else []
STATIC_ROOT = BASE_DIR / "staticfiles"

MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# ------------------------------------------------------------------ security (production)
if not DEBUG:
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_SSL_REDIRECT = env_bool("SECURE_SSL_REDIRECT", "True")

# ------------------------------------------------------------------ AM Express business settings
# Branding used by core.context_processors.brand in every template.
COMPANY_NAME = os.environ.get("COMPANY_NAME", "AM Express")
COMPANY_TAGLINE = os.environ.get("COMPANY_TAGLINE", "Delivering Trust, Every Mile.")

# Subscription pricing shown on the pricing page and used by the
# subscription payment workflow (amounts in PKR).
SUBSCRIPTION_PRICE_PKR = env_int("SUBSCRIPTION_PRICE_PKR", 5000)
SUBSCRIPTION_CURRENCY = "PKR"
SUBSCRIPTION_DEFAULT_MONTHS = 1
SUBSCRIPTION_DAYS = env_int("SUBSCRIPTION_DAYS", 30)