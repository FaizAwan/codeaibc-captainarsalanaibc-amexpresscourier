from django.apps import AppConfig


class CoreConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "core"
    verbose_name = "AM Express Core"

    def ready(self):
        # Import admin registrations so they load with the app.
        from . import admin  # noqa: F401