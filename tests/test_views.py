# tests/test_views.py
import pytest
from django.test import RequestFactory
from minhde_django_admin_auto.views.metadata_views import (
    MetadataAdminPage, AdminDashboardView, DynamicAdminView,
    create_admin_view_from_config, TemplateRegistry
)


class TestMetadataAdminPage:
    """Test MetadataAdminPage functionality"""

    def test_initialization(self):
        """Test MetadataAdminPage initialization"""
        page = MetadataAdminPage()
        assert page.metadata_config is None

    def test_setup_without_config(self, request_factory, user):
        """Test setup without configuration"""
        request = request_factory.get('/')
        request.user = user

        page = MetadataAdminPage()
        page.setup(request)

        assert page.metadata_config is None

    def test_apply_metadata_config(self, mocker):
        """Test applying metadata configuration"""
        page = MetadataAdminPage()

        # Mock metadata config
        mock_config = mocker.Mock()
        mock_config.verbose_name = "Test Config"
        mock_config.permissions = []
        mock_config.base_template = "test_base.html"
        mock_config.table_template = "test_table.html"
        mock_config.search_template = "test_search.html"
        mock_config.filter_template = "test_filter.html"
        mock_config.pagination_template = "test_pagination.html"
        mock_config.get_table_fields.return_value = ['field1', 'field2']
        mock_config.get_table_headers.return_value = ['Field 1', 'Field 2']
        mock_config.field_formats = {}
        mock_config.data_source = None
        mock_config.get_search_fields.return_value = ['field1']
        mock_config.get_filter_config.return_value = {'status': ['active']}
        mock_config.is_feature_enabled.return_value = True

        page.metadata_config = mock_config
        page._apply_metadata_config()

        assert page.page_title == "Test Config"
        assert page.base_template == "test_base.html"
        assert page.table_fields == ['field1', 'field2']
        assert page.enable_search is True


class TestAdminDashboardView:
    """Test AdminDashboardView functionality"""

    def test_initialization(self):
        """Test AdminDashboardView initialization"""
        view = AdminDashboardView()
        assert view.template_name == "minhde_django_admin_auto/layout/admin_dashboard.html"
        assert view.context_object_name == "admin_pages"

    def test_get_queryset(self, mocker):
        """Test get_queryset method"""
        mock_get_available_pages = mocker.patch(
            'minhde_django_admin_auto.views.metadata_views.get_available_pages'
        )
        mock_get_available_pages.return_value = [{'name': 'test_page'}]

        view = AdminDashboardView()
        queryset = view.get_queryset()

        assert queryset == [{'name': 'test_page'}]

    def test_get_context_data(self, mocker):
        """Test get_context_data method"""
        mock_get_available_pages = mocker.patch(
            'minhde_django_admin_auto.views.metadata_views.get_available_pages'
        )
        mock_get_available_pages.return_value = []

        view = AdminDashboardView()
        context = view.get_context_data()

        assert context['page_title'] == "Minhde Admin Dashboard"
        assert 'available_templates' in context


class TestDynamicAdminView:
    """Test DynamicAdminView functionality"""

    def test_initialization(self):
        """Test DynamicAdminView initialization"""
        view = DynamicAdminView()
        assert hasattr(view, 'config_name')

    def test_setup_with_config_name(self, request_factory, user, mocker):
        """Test setup with config name"""
        request = request_factory.get('/')
        request.user = user

        # Mock get_admin_config to return a config
        mock_config = mocker.Mock()
        mock_get_admin_config = mocker.patch(
            'minhde_django_admin_auto.views.metadata_views.get_admin_config'
        )