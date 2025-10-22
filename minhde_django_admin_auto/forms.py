# minhde_django_admin_auto/forms.py
from django import forms

# Example inline form base -- project can extend
class InlineModelStatusForm(forms.ModelForm):
    class Meta:
        fields = ['status']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if 'status' in self.fields:
            self.fields['status'].widget.attrs.update({'class': 'border px-2 py-1 rounded'})