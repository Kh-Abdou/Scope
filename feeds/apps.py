from django.apps import AppConfig


class FeedsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'feeds'
    verbose_name = 'Feeds (in-progress)'

    def ready(self):
        from .models import Item
        # Clear all items on startup for fresh start
        # Item.objects.all().delete()
        # print("Cleared all items on startup.")
