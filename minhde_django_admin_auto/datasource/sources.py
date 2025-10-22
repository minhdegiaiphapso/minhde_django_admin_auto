# minhde_django_admin_auto/datasource/sources.py
import requests
from django.db.models import QuerySet
from .base import AbstractDataSource


class ListDataSource(AbstractDataSource):
    """Data source from Python list"""

    def __init__(self, data, fields=None):
        self.data = data
        self._fields = fields or self._infer_fields()

    def get_queryset(self, request):
        return self.data

    def get_fields(self):
        return self._fields

    def _infer_fields(self):
        if not self.data:
            return []

        first_item = self.data[0]
        if isinstance(first_item, dict):
            return list(first_item.keys())
        elif hasattr(first_item, '_asdict'):  # Named tuple
            return list(first_item._asdict().keys())
        else:
            # Assume it's a list of values - create generic field names
            return [f'field_{i}' for i in range(len(first_item))]

    def filter_queryset(self, queryset, filters, search):
        filtered_data = self.data

        # Apply search
        if search and self._fields:
            search_lower = search.lower()
            filtered_data = [
                item for item in filtered_data
                if any(search_lower in str(self._get_item_value(item, field)).lower()
                       for field in self._fields)
            ]

        # Apply filters
        if filters:
            for field, value in filters.items():
                if value:
                    filtered_data = [
                        item for item in filtered_data
                        if str(self._get_item_value(item, field)) == str(value)
                    ]

        return filtered_data

    def _get_item_value(self, item, field):
        if isinstance(item, dict):
            return item.get(field)
        elif hasattr(item, '_asdict'):
            return getattr(item, field, None)
        else:
            # Assume it's a list/tuple - use field index
            try:
                field_index = self._fields.index(field)
                return item[field_index] if field_index < len(item) else None
            except (ValueError, IndexError):
                return None


class DictDataSource(AbstractDataSource):
    """Data source from Python dictionary"""

    def __init__(self, data, fields=None):
        self.data = data
        self._fields = fields or list(data.keys()) if data else []

    def get_queryset(self, request):
        # Convert dict to list of records
        if not self.data:
            return []

        # Assuming dict of {id: data} or {field: values}
        first_key = next(iter(self.data))
        if isinstance(self.data[first_key], (list, tuple)):
            # {field_name: [values]}
            return self._transpose_dict()
        else:
            # {id: {field: value}}
            return list(self.data.values())

    def get_fields(self):
        return self._fields

    def _transpose_dict(self):
        """Transpose {field: [values]} to [{field: value}]"""
        if not self.data:
            return []

        field_names = list(self.data.keys())
        record_count = len(self.data[field_names[0]])

        records = []
        for i in range(record_count):
            record = {}
            for field in field_names:
                if i < len(self.data[field]):
                    record[field] = self.data[field][i]
            records.append(record)

        return records


class FunctionDataSource(AbstractDataSource):
    """Data source from function call"""

    def __init__(self, function, fields=None, cache_timeout=0):
        self.function = function
        self._fields = fields
        self.cache_timeout = cache_timeout
        self._cache = None
        self._cache_timestamp = 0

    def get_queryset(self, request):
        # Simple caching mechanism
        import time
        current_time = time.time()

        if (self._cache is None or
                current_time - self._cache_timestamp > self.cache_timeout):
            self._cache = self.function(request)
            self._cache_timestamp = current_time

        return self._cache

    def get_fields(self):
        if self._fields:
            return self._fields

        # Try to infer from first item
        data = self.get_queryset(None)
        if data and hasattr(data, '__iter__'):
            first_item = next(iter(data), None)
            if first_item:
                if isinstance(first_item, dict):
                    return list(first_item.keys())
                elif hasattr(first_item, '_asdict'):
                    return list(first_item._asdict().keys())

        return []


class APIDataSource(AbstractDataSource):
    """Data source from API call"""

    def __init__(self, url, method='GET', headers=None, params=None, fields=None,
                 data_path=None, cache_timeout=300):
        self.url = url
        self.method = method
        self.headers = headers or {}
        self.params = params or {}
        self._fields = fields
        self.data_path = data_path  # JSON path to extract data
        self.cache_timeout = cache_timeout
        self._cache = None
        self._cache_timestamp = 0

    def get_queryset(self, request):
        import time
        import requests

        current_time = time.time()

        if (self._cache is None or
                current_time - self._cache_timestamp > self.cache_timeout):

            try:
                if self.method.upper() == 'GET':
                    response = requests.get(self.url, headers=self.headers,
                                            params=self.params, timeout=30)
                else:
                    response = requests.post(self.url, headers=self.headers,
                                             json=self.params, timeout=30)

                response.raise_for_status()
                data = response.json()

                # Extract data using data_path if provided
                if self.data_path:
                    data = self._extract_data_path(data, self.data_path)

                self._cache = data
                self._cache_timestamp = current_time

            except requests.RequestException as e:
                # Log error and return empty list
                import logging
                logger = logging.getLogger(__name__)
                logger.error(f"API data source error: {e}")
                return []

        return self._cache

    def get_fields(self):
        if self._fields:
            return self._fields

        data = self.get_queryset(None)
        if data and isinstance(data, list) and len(data) > 0:
            first_item = data[0]
            if isinstance(first_item, dict):
                return list(first_item.keys())

        return []

    def _extract_data_path(self, data, path):
        """Extract data using dot notation path"""
        keys = path.split('.')
        current = data
        for key in keys:
            if isinstance(current, dict) and key in current:
                current = current[key]
            elif isinstance(current, list) and key.isdigit():
                current = current[int(key)]
            else:
                return []
        return current if isinstance(current, list) else [current]


class CustomQueryDataSource(AbstractDataSource):
    """Data source from raw SQL or complex query"""

    def __init__(self, query, fields=None, params=None, model=None):
        self.query = query
        self.params = params or {}
        self._fields = fields
        self.model = model

    def get_queryset(self, request):
        from django.db import connection

        with connection.cursor() as cursor:
            cursor.execute(self.query, self.params)

            if self._fields:
                # Return as list of dicts
                columns = self._fields
                return [
                    dict(zip(columns, row))
                    for row in cursor.fetchall()
                ]
            else:
                # Return as list of tuples
                return cursor.fetchall()

    def get_fields(self):
        if self._fields:
            return self._fields

        # Try to infer from model
        if self.model:
            return [f.name for f in self.model._meta.fields]

        return []