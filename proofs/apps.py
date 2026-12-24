from django.apps import AppConfig


class ProofsConfig(AppConfig):
    name = "proofs"

    def ready(self):
        from . import signals  # Register receivers once the models are loaded.
