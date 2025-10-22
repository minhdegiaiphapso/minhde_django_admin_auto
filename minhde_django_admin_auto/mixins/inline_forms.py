# minhde_django_admin_auto/mixins/inline_forms.py
from django.shortcuts import redirect
from django.contrib import messages

class InlineFormMixin:
    inline_form_class = None  # a ModelForm class
    inline_pk_field = 'id'    # name of hidden input containing pk

    def post(self, request, *args, **kwargs):
        if 'inline_edit' in request.POST:
            pk = request.POST.get(self.inline_pk_field)
            if not pk:
                messages.error(request, 'Missing PK for inline edit')
                return redirect(request.path)
            Model = getattr(self, 'model', None)
            if Model is None:
                messages.error(request, 'Model not defined for inline edit')
                return redirect(request.path)
            try:
                instance = Model.objects.get(pk=pk)
            except Model.DoesNotExist:
                messages.error(request, 'Object not found')
                return redirect(request.path)

            form = self.inline_form_class(request.POST, instance=instance)
            if form.is_valid():
                form.save()
                messages.success(request, 'Cập nhật thành công')
            else:
                messages.error(request, 'Dữ liệu không hợp lệ')
            return redirect(request.path)
        return super().post(request, *args, **kwargs)