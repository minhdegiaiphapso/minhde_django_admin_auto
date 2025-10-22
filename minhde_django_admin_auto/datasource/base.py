# minhde_django_admin_auto/datasource/base.py
class AbstractDataSource:
    """
    Abstract base class for all data sources
    """
    def get_queryset(self, request):
        """
        Return the data for the admin page
        Can be a QuerySet, list, or any iterable
        """
        raise NotImplementedError()

    def get_fields(self):
        """
        Return list of field names to display
        """
        return []

    def filter_queryset(self, queryset, filters, search):
        """
        Apply filters and search to the queryset
        Override for custom filtering logic
        """
        return queryset