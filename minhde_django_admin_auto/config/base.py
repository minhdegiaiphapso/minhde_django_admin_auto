# minhde_django_admin_auto/config/base.py
from django.apps import apps
from django.core.exceptions import ImproperlyConfigured
from ..datasource.registry import create_data_source
from .validators import validate_admin_config


class AdminConfig:
    """
    Base class for admin configuration from metadata
    """

    def __init__(self, config_dict):
        self.raw_config = config_dict
        self.validate_config()
        self._process_config()

    def validate_config(self):
        validate_admin_config(self.raw_config)

    def _process_config(self):
        config = self.raw_config

        # Basic properties
        self.name = config['name']
        self.verbose_name = config.get('verbose_name', self.name)
        self.permissions = config.get('permissions', [])

        # Data source configuration
        self.data_source_config = config.get('data_source', {})
        self.data_source = self._create_data_source()

        # If no data_source but model is provided, create basic model source
        if not self.data_source_config and 'model' in config:
            self.data_source_config = {
                'type': 'model',
                'model': config['model']
            }
            self.data_source = self._create_data_source()

        # Table configuration
        self.table_config = config.get('table', {})
        self.fields = self.table_config.get('fields', [])
        self.field_formats = self.table_config.get('field_formats', {})
        self.headers = self.table_config.get('headers', {})

        # Template configuration
        self.templates = config.get('templates', {})
        self.base_template = self.templates.get('base', 'minhde_django_admin_auto/layout/base.html')
        self.table_template = self.templates.get('table', 'minhde_django_admin_auto/components/table.html')
        self.search_template = self.templates.get('search', 'minhde_django_admin_auto/components/search.html')
        self.filter_template = self.templates.get('filter', 'minhde_django_admin_auto/components/filter.html')
        self.pagination_template = self.templates.get('pagination',
                                                      'minhde_django_admin_auto/components/pagination.html')

        # Features
        self.features = config.get('features', {})
        self.actions = config.get('actions', [])
        self.filters = config.get('filters', {})
        self.search = config.get('search', {})

        # UI
        self.ui = config.get('ui', {})

    def _create_data_source(self):
        if not self.data_source_config:
            return None
        return create_data_source(self.data_source_config)

    def _get_model(self, model_path):
        """Get model class from string path"""
        try:
            app_label, model_name = model_path.split('.')
            return apps.get_model(app_label, model_name)
        except (ValueError, LookupError) as e:
            raise ImproperlyConfigured(f"Invalid model path: {model_path}. Error: {e}")

    def get_table_fields(self):
        if self.fields:
            return self.fields
        if self.data_source:
            return self.data_source.get_fields()
        return []

    def get_table_headers(self):
        if self.headers:
            return [self.headers.get(field, field.replace('_', ' ').title())
                    for field in self.get_table_fields()]
        return [field.replace('_', ' ').title() for field in self.get_table_fields()]

    def get_search_fields(self):
        return self.search.get('fields', [])

    def get_filter_config(self):
        return self.filters

    def get_actions_config(self):
        return self.actions

    def is_feature_enabled(self, feature):
        return self.features.get(feature, True)

    def to_view_kwargs(self):
        return {
            'model': getattr(self, 'model', None),
            'data_source': self.data_source,
            'page_title': self.verbose_name,
            'table_fields': self.get_table_fields(),
            'table_headers': self.get_table_headers(),
            'field_formats': self.field_formats,
            'search_fields': self.get_search_fields(),
            'filter_fields': self.get_filter_config(),
            'base_template': self.base_template,
            'table_template': self.table_template,
            'search_template': self.search_template,
            'filter_template': self.filter_template,
            'pagination_template': self.pagination_template,
            'enable_actions': self.is_feature_enabled('actions'),
            'enable_search': self.is_feature_enabled('search'),
            'enable_filters': self.is_feature_enabled('filters'),
            'enable_pagination': self.is_feature_enabled('pagination'),
        }