from django.apps import AppConfig


class CoreConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'core'

    def ready(self):
        # import signals to ensure setup tasks (like creating groups) run
        try:
            from . import signals  # noqa
        except Exception:
            pass
