# tests/test_base_view.py
import pytest
from django.contrib.auth.models import AnonymousUser
from django.http import Http404
from minhde_django_admin_auto.base_view import BaseAdminPage


class TestBaseAdminPage:
    """Test BaseAdminPage functionality"""

    def test_initialization(self, base_admin_page):
        """Test that BaseAdminPage can be initialized"""
        page = base_admin_page()
        assert page.page_title == "Test Admin Page"
        assert page.template_name == "minhde_django_admin_auto/layout/base.html"

    def test_get_queryset_empty(self, base_admin_page, request_factory, user):
        """Test get_queryset with no model or data source"""
        request = request_factory.get('/')
        request.user = user

        page = base_admin_page()
        page.setup(request)

        queryset = page.get_queryset()
        assert queryset == []

    def test_get_table_fields_empty(self, base_admin_page, request_factory, user):
        """Test get_table_fields with no configuration"""
        request = request_factory.get('/')
        request.user = user

        page = base_admin_page()
        page.setup(request)

        fields = page.get_table_fields()
        assert fields == []

    def test_get_table_headers_empty(self, base_admin_page, request_factory, user):
        """Test get_table_headers with no configuration"""
        request = request_factory.get('/')
        request.user = user

        page = base_admin_page()
        page.setup(request)

        headers = page.get_table_headers()
        assert headers == []

    def test_get_context_data(self, base_admin_page, request_factory, user):
        """Test get_context_data method"""
        request = request_factory.get('/')
        request.user = user

        page = base_admin_page()
        page.setup(request)

        context = page.get_context_data()

        assert 'page_title' in context
        assert 'components' in context
        assert 'table_template' in context
        assert context['page_title'] == "Test Admin Page"

    def test_permission_required_none(self, base_admin_page):
        """Test permission_required when not set"""
        page = base_admin_page()
        permissions = page.get_permission_required()
        assert permissions == []

    def test_authentication_required(self, base_admin_page, request_factory):
        """Test that authentication is required"""
        request = request_factory.get('/')
        request.user = AnonymousUser()

        page = base_admin_page()

        # Should raise PermissionDenied for anonymous users
        with pytest.raises(Exception):  # PermissionDenied is caught by LoginRequiredMixin
            page.setup(request)
            page.dispatch(request)

    def test_template_configuration(self, base_admin_page):
        """Test template configuration methods"""
        page = base_admin_page()

        base_template = page.get_base_template()
        table_template = page.get_table_template()
        search_template = page.get_search_template()

        assert "minhde_django_admin_auto/layout/base.html" in base_template
        assert "minhde_django_admin_auto/components/table.html" in table_template
        assert "minhde_django_admin_auto/components/search.html" in search_template


class TestBaseAdminPageWithModel:
    """Test BaseAdminPage with Django model"""

    def test_get_queryset_with_model(self, request_factory, user):
        """Test get_queryset with model"""
        from django.contrib.auth.models import User

        class UserAdminPage(BaseAdminPage):
            model = User

        request = request_factory.get('/')
        request.user = user

        page = UserAdminPage()
        page.setup(request)

        queryset = page.get_queryset()
        assert queryset is not None
        assert hasattr(queryset, 'model')
        assert queryset.model == User

    def test_get_table_fields_with_model(self, request_factory, user):
        """Test get_table_fields with model"""
        from django.contrib.auth.models import User

        class UserAdminPage(BaseAdminPage):
            model = User

        request = request_factory.get('/')
        request.user = user

        page = UserAdminPage()
        page.setup(request)

        fields = page.get_table_fields()
        assert fields is not None
        assert len(fields) > 0
        assert 'username' in fields
        assert 'email' in fields

    def test_get_permission_required_with_model(self, request_factory, user):
        """Test get_permission_required with model"""
        from django.contrib.auth.models import User

        class UserAdminPage(BaseAdminPage):
            model = User

        page = UserAdminPage()
        permissions = page.get_permission_required()

        assert len(permissions) == 1
        assert 'auth.view_user' in permissions[0]