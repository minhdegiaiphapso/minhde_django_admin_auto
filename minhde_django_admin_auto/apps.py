# minhde_django_admin_auto/apps.py
from django.apps import AppConfig


class MinhdeAdminAutoConfig(AppConfig):
    name = 'minhde_django_admin_auto'
    verbose_name = "Minhde Django Admin Auto Generator"

    def ready(self):
        # Import signals or other startup code here
        pass