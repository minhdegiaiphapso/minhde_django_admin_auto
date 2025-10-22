# minhde_django_admin_auto/datasource/registry.py
from django.apps import apps
from django.db.models import Q, QuerySet
from django.core.exceptions import ImproperlyConfigured
import importlib
from .base import AbstractDataSource
from .model import ModelDataSource
from .query import QueryDataSource
from .sources import (ListDataSource, DictDataSource, FunctionDataSource,
                      APIDataSource, CustomQueryDataSource)


class DataSourceRegistry:
    """
    Registry for different types of data sources
    """

    def __init__(self):
        self.sources = {
            'model': self.create_model_source,
            'queryset': self.create_queryset_source,
            'query': self.create_queryset_source,
            'list': self.create_list_source,
            'dict': self.create_dict_source,
            'function': self.create_function_source,
            'api': self.create_api_source,
            'custom': self.create_custom_source,
            'raw_sql': self.create_raw_sql_source,
        }

    def create_data_source(self, config):
        """Create data source from configuration"""
        source_type = config.get('type', 'model')

        if source_type not in self.sources:
            raise ImproperlyConfigured(f"Unsupported data source type: {source_type}")

        return self.sources[source_type](config)

    def create_model_source(self, config):
        """Create model-based data source"""
        model_path = config['model']
        try:
            app_label, model_name = model_path.split('.')
            model = apps.get_model(app_label, model_name)
        except (ValueError, LookupError) as e:
            raise ImproperlyConfigured(f"Invalid model path: {model_path}")

        return ModelDataSource(model)

    def create_queryset_source(self, config):
        """Create data source from raw queryset configuration"""
        model_path = config['model']
        try:
            app_label, model_name = model_path.split('.')
            model = apps.get_model(app_label, model_name)
        except (ValueError, LookupError) as e:
            raise ImproperlyConfigured(f"Invalid model path: {model_path}")

        queryset = model.objects.all()

        # Complex queryset building
        queryset = self._build_queryset(queryset, config)

        return QueryDataSource(queryset, fields=config.get('fields'))

    def create_list_source(self, config):
        """Create data source from list data"""
        data = config.get('data', [])
        fields = config.get('fields', [])

        return ListDataSource(data, fields)

    def create_dict_source(self, config):
        """Create data source from dictionary data"""
        data = config.get('data', {})
        fields = config.get('fields', [])

        return DictDataSource(data, fields)

    def create_function_source(self, config):
        """Create data source from function"""
        function_path = config['function']
        try:
            module_path, func_name = function_path.rsplit('.', 1)
            module = importlib.import_module(module_path)
            function = getattr(module, func_name)
        except (ValueError, ImportError, AttributeError) as e:
            raise ImproperlyConfigured(f"Invalid function path: {function_path}")

        return FunctionDataSource(function, fields=config.get('fields'))

    def create_api_source(self, config):
        """Create data source from API"""
        url = config['url']
        method = config.get('method', 'GET')
        headers = config.get('headers', {})
        params = config.get('params', {})
        data_path = config.get('data_path')

        return APIDataSource(url, method=method, headers=headers, params=params,
                             fields=config.get('fields'), data_path=data_path)

    def create_custom_source(self, config):
        """Create custom data source"""
        class_path = config['class']
        try:
            module_path, class_name = class_path.rsplit('.', 1)
            module = importlib.import_module(module_path)
            source_class = getattr(module, class_name)
        except (ValueError, ImportError, AttributeError) as e:
            raise ImproperlyConfigured(f"Invalid class path: {class_path}")

        return source_class(**config.get('params', {}))

    def create_raw_sql_source(self, config):
        """Create data source from raw SQL"""
        query = config['query']
        fields = config.get('fields', [])
        params = config.get('params', {})
        model_path = config.get('model')

        model = None
        if model_path:
            try:
                app_label, model_name = model_path.split('.')
                model = apps.get_model(app_label, model_name)
            except (ValueError, LookupError):
                pass

        return CustomQueryDataSource(query, fields=fields, params=params, model=model)

    def _build_queryset(self, queryset, config):
        """Build complex queryset from configuration"""

        # Annotations
        if 'annotations' in config:
            from django.db.models import Count, Sum, Avg, Max, Min, F, Value
            annotations = {}
            for key, annotation_config in config['annotations'].items():
                if isinstance(annotation_config, str):
                    # Simple field reference
                    if annotation_config.startswith('F('):
                        annotations[key] = F(annotation_config[2:-1])
                    else:
                        annotations[key] = F(annotation_config)
                elif isinstance(annotation_config, dict):
                    # Complex annotation
                    annotation_type = annotation_config.get('type', 'expression')
                    if annotation_type == 'count':
                        annotations[key] = Count(annotation_config['field'])
                    elif annotation_type == 'sum':
                        annotations[key] = Sum(annotation_config['field'])
                    elif annotation_type == 'avg':
                        annotations[key] = Avg(annotation_config['field'])

            queryset = queryset.annotate(**annotations)

        # Complex filters
        if 'filters' in config:
            filters = config['filters']
            if isinstance(filters, dict):
                queryset = queryset.filter(**filters)
            elif isinstance(filters, list):
                # Q objects for complex filtering
                q_objects = []
                for filter_item in filters:
                    if isinstance(filter_item, dict):
                        q_objects.append(Q(**filter_item))
                if q_objects:
                    final_q = q_objects[0]
                    for q in q_objects[1:]:
                        final_q |= q
                    queryset = queryset.filter(final_q)

        # Ordering
        if 'ordering' in config:
            queryset = queryset.order_by(*config['ordering'])

        # Select related
        if 'select_related' in config:
            queryset = queryset.select_related(*config['select_related'])

        # Prefetch related
        if 'prefetch_related' in config:
            queryset = queryset.prefetch_related(*config['prefetch_related'])

        # Values/values_list
        if 'values' in config:
            queryset = queryset.values(*config['values'])
        elif 'values_list' in config:
            flat = config.get('flat', False)
            queryset = queryset.values_list(*config['values_list'], flat=flat)

        return queryset


# Global registry instance
_registry = None


def get_data_source_registry():
    global _registry
    if _registry is None:
        _registry = DataSourceRegistry()
    return _registry


def create_data_source(config):
    return get_data_source_registry().create_data_source(config)