from django.apps import AppConfig


class DemonstrationsConfig(AppConfig):
    name = 'demonstrations'

    def ready(self):
        from . import signals  # Register receivers once the app is loaded.
