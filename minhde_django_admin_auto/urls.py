# minhde_django_admin_auto/urls.py
from django.urls import path, include
from .views.metadata_views import AdminDashboardView, DynamicAdminView
from .metadata.loader import get_available_pages

app_name = 'minhde_admin_auto'


def get_metadata_urls():
    """Automatically generate URLs from available metadata configurations"""
    from .views.metadata_views import create_admin_view_from_config

    urlpatterns = []
    pages = get_available_pages()

    for page in pages:
        view_class = create_admin_view_from_config(page['name'])
        urlpatterns.append(
            path(f"{page['name']}/", view_class.as_view(), name=f"admin_{page['name']}")
        )

    return urlpatterns


urlpatterns = [
    path('', AdminDashboardView.as_view(), name='admin_dashboard'),
    path('config/<str:config_name>/', DynamicAdminView.as_view(), name='dynamic_admin'),
]

# Add auto-generated URLs
urlpatterns += get_metadata_urls()