# minhde_django_admin_auto/views/metadata_views.py
from django.views.generic import ListView, View
from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse, Http404
from django.template.loader import get_template
from ..base_view import BaseAdminPage
from ..metadata.loader import get_admin_config, get_available_pages
from ..config.base import AdminConfig


class MetadataAdminPage(BaseAdminPage):
    """
    Admin page driven by metadata configuration
    """

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.metadata_config = None

    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)

        config_name = getattr(self, 'config_name', None) or kwargs.get('config_name')
        if config_name:
            self.metadata_config = get_admin_config(config_name)
            if self.metadata_config:
                self._apply_metadata_config()
            else:
                raise Http404(f"Admin configuration '{config_name}' not found")

    def _apply_metadata_config(self):
        config = self.metadata_config

        # Apply basic properties
        self.model = getattr(config, 'model', None)
        self.page_title = config.verbose_name
        self.permission_required = config.permissions

        # Apply template configuration
        self.base_template = config.base_template
        self.table_template = config.table_template
        self.search_template = config.search_template
        self.filter_template = config.filter_template
        self.pagination_template = config.pagination_template

        # Apply table configuration
        self.table_fields = config.get_table_fields()
        self.table_headers = config.get_table_headers()
        self.field_formats = config.field_formats

        # Apply data source
        self.data_source = config.data_source

        # Apply features
        self.search_fields = config.get_search_fields()
        self.filter_fields = config.get_filter_config()

        # Enable/disable features
        self.enable_search = config.is_feature_enabled('search')
        self.enable_filters = config.is_feature_enabled('filters')
        self.enable_actions = config.is_feature_enabled('actions')
        self.enable_pagination = config.is_feature_enabled('pagination')

    def get_queryset(self):
        if self.data_source:
            return self.data_source.get_queryset(self.request)
        return super().get_queryset()


class TemplateRegistry:
    """
    Registry for managing available templates
    """

    @staticmethod
    def get_available_templates():
        """Get list of available template options"""
        return {
            'base_templates': [
                'minhde_django_admin_auto/layout/base.html',
                'minhde_admin_auto/layout/base.html',
                'admin/layout/base.html',
            ],
            'table_templates': [
                'minhde_django_admin_auto/components/table.html',
                'minhde_django_admin_auto/components/table_with_actions.html',
                'minhde_django_admin_auto/components/table_inline.html',
                'minhde_admin_auto/components/table.html',
                'minhde_admin_auto/components/table_with_actions.html',
                'minhde_admin_auto/components/table_inline.html',
            ],
            'component_templates': [
                'minhde_django_admin_auto/components/search.html',
                'minhde_django_admin_auto/components/filter.html',
                'minhde_django_admin_auto/components/pagination.html',
                'minhde_admin_auto/components/search.html',
                'minhde_admin_auto/components/filter.html',
                'minhde_admin_auto/components/pagination.html',
            ]
        }

    @staticmethod
    def validate_template(template_path):
        """Check if template exists"""
        try:
            get_template(template_path)
            return True
        except:
            return False


class AdminDashboardView(ListView):
    template_name = "minhde_django_admin_auto/layout/admin_dashboard.html"
    context_object_name = "admin_pages"

    def get_queryset(self):
        return get_available_pages()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = "Minhde Admin Dashboard"
        context['available_templates'] = TemplateRegistry.get_available_templates()
        return context


class DynamicAdminView(MetadataAdminPage):
    def setup(self, request, *args, **kwargs):
        self.config_name = kwargs.get('config_name')
        super().setup(request, *args, **kwargs)


def create_admin_view_from_config(config_name):
    config = get_admin_config(config_name)
    if not config:
        raise ValueError(f"Configuration '{config_name}' not found")

    view_class = type(
        f"{config_name.capitalize()}AdminView",
        (MetadataAdminPage,),
        {'config_name': config_name}
    )

    return view_class


class MetadataAPIView(View):
    """
    API view for metadata operations
    """

    def get(self, request, *args, **kwargs):
        """Get available configurations"""
        pages = get_available_pages()
        return JsonResponse({'pages': pages})