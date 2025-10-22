# minhde_django_admin_auto/mixins/table_search_filter.py
from django.db.models import Q

class BaseTableMixin:
    model = None
    queryset = None
    table_fields = None
    table_headers = None

    def get_queryset(self):
        if getattr(self, 'queryset', None) is not None:
            return self.queryset
        if getattr(self, 'data_source', None):
            return self.data_source.get_queryset(self.request)
        if self.model:
            return self.model.objects.all()
        return []

class BaseSearchMixin:
    search_fields = []
    search_param = 'search'

    def apply_search(self, queryset):
        q = self.request.GET.get(self.search_param)
        if not q or not self.search_fields:
            return queryset

        # if queryset is values() (dict-like) or QuerySet
        try:
            query = Q()
            for f in self.search_fields:
                query |= Q(**{f + '__icontains': q})
            return queryset.filter(query)
        except Exception:
            # fallback for list of dicts
            if isinstance(queryset, list):
                return [r for r in queryset if any(q.lower() in str(r.get(k, '')).lower() for k in self.search_fields)]
        return queryset

    def get_search_context(self):
        return {
            'placeholder': 'Tìm kiếm...',
            'value': self.request.GET.get(self.search_param, '')
        }

class BaseFilterMixin:
    filter_fields = {}  # {'status': ['pending','paid']}

    def apply_filters(self, queryset):
        if not self.filter_fields:
            return queryset
        params = {}
        for field in self.filter_fields.keys():
            v = self.request.GET.get(field)
            if v:
                params[field] = v
        if not params:
            return queryset
        try:
            return queryset.filter(**params)
        except Exception:
            # fallback for list of dicts
            if isinstance(queryset, list):
                return [r for r in queryset if all(str(r.get(k)) == str(v) for k, v in params.items())]
        return queryset

    def get_filter_context(self):
        # produce filter metadata for template
        return {
            'fields': self.filter_fields,
            'selected': {k: self.request.GET.get(k, '') for k in self.filter_fields.keys()}
        }