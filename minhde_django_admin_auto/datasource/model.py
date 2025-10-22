# minhde_django_admin_auto/datasource/model.py
from .base import AbstractDataSource

class ModelDataSource(AbstractDataSource):
    """
    Data source for Django models
    """
    def __init__(self, model):
        self.model = model

    def get_queryset(self, request):
        return self.model.objects.all()

    def get_fields(self):
        return [f.name for f in self.model._meta.fields if f.name != 'id']