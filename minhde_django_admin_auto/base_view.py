# minhde_django_admin_auto/base_view.py
from django.views.generic import TemplateView
from django.contrib.auth.mixins import PermissionRequiredMixin, LoginRequiredMixin
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect
from django.contrib import messages
from django.template.loader import get_template
from .mixins.table_search_filter import BaseTableMixin, BaseFilterMixin, BaseSearchMixin
from .mixins.pagination import BasePaginationMixin
from .mixins.inline_forms import InlineFormMixin
from .mixins.actions import ActionMixin
from .formatters import ColumnFormatter


@method_decorator(csrf_protect, name='dispatch')
class BaseAdminPage(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    ActionMixin,
    InlineFormMixin,
    BaseTableMixin,
    BaseSearchMixin,
    BaseFilterMixin,
    BasePaginationMixin,
    TemplateView,
):
    template_name = "minhde_django_admin_auto/layout/base.html"
    page_title = "Admin Page"
    permission_required = None
    model = None
    data_source = None
    table_fields = None
    table_headers = None
    field_formats = {}
    formatter = ColumnFormatter()

    # Template configuration - can be overridden
    base_template = "minhde_django_admin_auto/layout/base.html"
    table_template = "minhde_django_admin_auto/components/table.html"
    search_template = "minhde_django_admin_auto/components/search.html"
    filter_template = "minhde_django_admin_auto/components/filter.html"
    pagination_template = "minhde_django_admin_auto/components/pagination.html"
    dashboard_template = "minhde_django_admin_auto/layout/admin_dashboard.html"

    enable_actions = False
    enable_search = True
    enable_filters = True
    enable_pagination = True

    def get_permission_required(self):
        if self.permission_required is None and self.model:
            app_label = self.model._meta.app_label
            model_name = self.model._meta.model_name
            return [f'{app_label}.view_{model_name}']
        return self.permission_required or []

    def get_template_names(self):
        """Override to allow custom templates"""
        if hasattr(self, 'template_name') and self.template_name:
            return [self.template_name]
        return super().get_template_names()

    def get_base_template(self):
        """Get base template with fallback"""
        return getattr(self, 'base_template', "minhde_django_admin_auto/layout/base.html")

    def get_table_template(self):
        """Get table template with fallback and customization support"""
        # Check for project-level override
        custom_template = f"minhde_admin_auto/components/table.html"
        try:
            get_template(custom_template)
            return custom_template
        except:
            return getattr(self, 'table_template', "minhde_django_admin_auto/components/table.html")

    def get_search_template(self):
        """Get search template with fallback"""
        custom_template = f"minhde_admin_auto/components/search.html"
        try:
            get_template(custom_template)
            return custom_template
        except:
            return getattr(self, 'search_template', "minhde_django_admin_auto/components/search.html")

    def get_filter_template(self):
        """Get filter template with fallback"""
        custom_template = f"minhde_admin_auto/components/filter.html"
        try:
            get_template(custom_template)
            return custom_template
        except:
            return getattr(self, 'filter_template', "minhde_django_admin_auto/components/filter.html")

    def get_pagination_template(self):
        """Get pagination template with fallback"""
        custom_template = f"minhde_admin_auto/components/pagination.html"
        try:
            get_template(custom_template)
            return custom_template
        except:
            return getattr(self, 'pagination_template', "minhde_django_admin_auto/components/pagination.html")

    def get_queryset(self):
        if self.data_source:
            qs = self.data_source.get_queryset(self.request)
            return qs

        if self.model is not None:
            return self.model.objects.all()

        return []

    def get_table_fields(self):
        if self.table_fields:
            return self.table_fields

        if self.model:
            return [f.name for f in self.model._meta.fields if f.name != 'id']

        if self.data_source and hasattr(self.data_source, 'get_fields'):
            return self.data_source.get_fields()

        return []

    def get_table_headers(self):
        if self.table_headers:
            return self.table_headers

        fields = self.get_table_fields()
        headers = []
        for field in fields:
            header = field.replace('_', ' ').title()
            headers.append(header)
        return headers

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = self.page_title

        # Add template paths to context for customization
        context['base_template'] = self.get_base_template()
        context['table_template'] = self.get_table_template()
        context['search_template'] = self.get_search_template()
        context['filter_template'] = self.get_filter_template()
        context['pagination_template'] = self.get_pagination_template()

        # Get and process queryset
        qs = self.get_queryset()
        qs = self.apply_search(qs)
        qs = self.apply_filters(qs)

        # Pagination
        if self.enable_pagination:
            page_obj = self.paginate_queryset(qs)
            iterable = page_obj.object_list if hasattr(page_obj, 'object_list') else page_obj
        else:
            page_obj = None
            iterable = qs

        # Prepare table data
        fields = self.get_table_fields()
        headers = self.get_table_headers()

        rows = []
        for item in iterable:
            if isinstance(item, dict):
                row_vals = [self.formatter.format(field, item.get(field), self.field_formats) for field in fields]
                pk = item.get('pk') or item.get('id') or item.get('pk__in')
            else:
                try:
                    row_vals = [self.formatter.format(field, getattr(item, field, None), self.field_formats) for field
                                in fields]
                    pk = getattr(item, 'pk', None)
                except Exception:
                    row_vals = [str(v) for v in item] if hasattr(item, '__iter__') else [str(item)]
                    pk = None

            rows.append({
                'cols': row_vals,
                'pk': pk,
                'raw': item,
            })

        # Build components context
        components = {}

        if self.enable_search:
            components['search'] = {
                **self.get_search_context(),
                'template': self.get_search_template()
            }

        if self.enable_filters:
            components['filter'] = {
                **self.get_filter_context(),
                'template': self.get_filter_template()
            }

        components['table'] = {
            'headers': headers,
            'rows': rows,
            'pagination': self.get_pagination_context(page_obj) if self.enable_pagination else {},
            'template': self.get_table_template()
        }

        if self.enable_actions:
            components['actions'] = [action(self) for action in self.actions]

        context['components'] = components
        return context