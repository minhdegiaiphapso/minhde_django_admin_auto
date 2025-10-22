# minhde_django_admin_auto/views.py
from .base_view import BaseAdminPage
from .datasource.model import ModelDataSource
from .mixins.actions import DeleteSelectedAction, MarkPaidAction


class ExampleAdminView(BaseAdminPage):
    page_title = "Quản lý Ví dụ"
    template_name = "minhde_django_admin_auto/layout/base.html"
    table_template = "minhde_django_admin_auto/components/table_with_actions.html"
    enable_actions = True
    enable_search = True
    enable_filters = True

    # Example configuration
    model = None  # Set your model here
    table_fields = ['name', 'email', 'status', 'created_at']
    field_formats = {
        'created_at': 'datetime',
        'status': 'status',
    }
    search_fields = ['name', 'email']
    filter_fields = {
        'status': ['active', 'inactive', 'pending']
    }
    actions = [DeleteSelectedAction, MarkPaidAction]