# tests/test_urls.py
import pytest
from django.urls import reverse, resolve
from minhde_django_admin_auto.urls import urlpatterns


class TestURLs:
    """Test URL configuration"""

    def test_admin_dashboard_url(self):
        """Test admin dashboard URL"""
        url = reverse('minhde_admin_auto:admin_dashboard')
        assert url == '/minhde-admin/'

        resolver = resolve(url)
        assert resolver.func.__name__ == 'AdminDashboardView'

    def test_dynamic_admin_url(self):
        """Test dynamic admin URL"""
        url = reverse('minhde_admin_auto:dynamic_admin', kwargs={'config_name': 'test_config'})
        assert '/minhde-admin/config/test_config/' in url

        resolver = resolve('/minhde-admin/config/test_config/')
        assert resolver.func.__name__ == 'DynamicAdminView'
        assert resolver.kwargs['config_name'] == 'test_config'

    def test_urlpatterns_structure(self):
        """Test URL patterns structure"""
        assert len(urlpatterns) >= 2  # At least dashboard and dynamic admin

        # Check for named patterns
        url_names = [pattern.name for pattern in urlpatterns if hasattr(pattern, 'name')]
        assert 'admin_dashboard' in url_names
        assert 'dynamic_admin' in url_names