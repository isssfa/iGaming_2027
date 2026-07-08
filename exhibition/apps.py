from django.apps import AppConfig


class ExhibitionConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'exhibition'

    def ready(self):
        import exhibition.signals  # noqa: F401
