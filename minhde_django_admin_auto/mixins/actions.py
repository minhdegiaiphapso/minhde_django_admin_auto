# minhde_django_admin_auto/mixins/actions.py
from django.contrib import messages
from django.utils.translation import gettext_lazy as _


class BaseAction:
    name = None
    label = None
    permission = None
    confirmation_message = None

    def __init__(self, view):
        self.view = view

    def has_permission(self, request):
        if not self.permission:
            return True
        return request.user.has_perm(self.permission)

    def get_confirmation_message(self, count):
        if self.confirmation_message:
            return self.confirmation_message.format(count=count)
        return _("Bạn có chắc chắn muốn thực hiện hành động này trên {count} mục?")

    def apply(self, request, queryset):
        raise NotImplementedError()


class DeleteSelectedAction(BaseAction):
    name = 'delete_selected'
    label = _('Xóa đã chọn')
    confirmation_message = _("Bạn có chắc chắn muốn xóa {count} mục đã chọn?")

    def apply(self, request, queryset):
        try:
            count = queryset.count() if hasattr(queryset, 'count') else len(queryset)
            deleted_count = queryset.delete()[0] if hasattr(queryset, 'delete') else len(queryset)
            messages.success(request, _(f'Đã xóa {deleted_count} mục thành công'))
        except Exception as e:
            messages.error(request, _(f'Lỗi khi xóa: {str(e)}'))


class MarkPaidAction(BaseAction):
    name = 'mark_paid'
    label = _('Đánh dấu đã thanh toán')

    def apply(self, request, queryset):
        try:
            updated = queryset.update(status='paid')
            messages.success(request, _(f'Đã cập nhật {updated} mục thành công'))
        except Exception as e:
            messages.error(request, _(f'Lỗi khi cập nhật: {str(e)}'))


class ExportCSVAction(BaseAction):
    name = 'export_csv'
    label = _('Xuất CSV')

    def apply(self, request, queryset):
        # This would typically generate and return a CSV file
        messages.info(request, _('Chức năng xuất CSV đang được phát triển'))


class ActionMixin:
    actions = [DeleteSelectedAction, MarkPaidAction]

    def get_actions(self):
        return [action_class for action_class in self.actions]

    def post(self, request, *args, **kwargs):
        action_name = request.POST.get('action')
        if action_name:
            selected = request.POST.getlist('selected_ids')
            if selected:
                qs = self.get_queryset().filter(pk__in=selected)
                for action_class in self.get_actions():
                    if action_class.name == action_name:
                        action = action_class(self)
                        if action.has_permission(request):
                            action.apply(request, qs)
                        break

        # Handle inline forms
        return super().post(request, *args, **kwargs)