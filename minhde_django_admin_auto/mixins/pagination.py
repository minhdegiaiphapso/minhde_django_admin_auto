# minhde_django_admin_auto/mixins/pagination.py
from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage

class BasePaginationMixin:
    paginate_by = 20
    page_param = 'page'

    def paginate_queryset(self, queryset):
        # queryset can be a Django QuerySet or list
        try:
            paginator = Paginator(queryset, self.paginate_by)
            page = self.request.GET.get(self.page_param, 1)
            try:
                page_obj = paginator.page(page)
            except PageNotAnInteger:
                page_obj = paginator.page(1)
            except EmptyPage:
                page_obj = paginator.page(paginator.num_pages)
            return page_obj
        except Exception:
            # fallback: non-paginable (list)
            return queryset

    def get_pagination_context(self, page_obj):
        if not hasattr(page_obj, 'paginator'):
            return {}
        return {
            'has_previous': page_obj.has_previous(),
            'has_next': page_obj.has_next(),
            'previous_page': page_obj.previous_page_number() if page_obj.has_previous() else None,
            'next_page': page_obj.next_page_number() if page_obj.has_next() else None,
            'current_page': page_obj.number,
            'total_pages': page_obj.paginator.num_pages,
        }