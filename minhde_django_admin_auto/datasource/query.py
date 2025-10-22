# minhde_django_admin_auto/datasource/query.py
from .base import AbstractDataSource


class QueryDataSource(AbstractDataSource):
    """
    Data source for pre-defined querysets
    """

    def __init__(self, queryset, fields=None):
        self.queryset = queryset
        self._fields = fields

    def get_queryset(self, request):
        return self.queryset

    def get_fields(self):
        if self._fields:
            return self._fields

        # try to infer from queryset model
        try:
            return [f.name for f in self.queryset.model._meta.fields]
        except Exception:
            return []

    def filter_queryset(self, queryset, filters, search):
        # by default, do nothing – allow view to call .filter as needed
        return queryset