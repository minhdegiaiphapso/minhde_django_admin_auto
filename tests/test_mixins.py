# tests/test_mixins.py
import pytest
from django.contrib import messages
from django.http import HttpRequest
from minhde_django_admin_auto.mixins.actions import BaseAction, DeleteSelectedAction, MarkPaidAction, ActionMixin
from minhde_django_admin_auto.mixins.pagination import BasePaginationMixin
from minhde_django_admin_auto.mixins.table_search_filter import BaseSearchMixin, BaseFilterMixin


class TestBaseAction:
    """Test BaseAction functionality"""

    def test_initialization(self):
        """Test BaseAction initialization"""

        class TestAction(BaseAction):
            name = "test_action"
            label = "Test Action"

            def apply(self, request, queryset):
                pass

        action = TestAction(view=None)
        assert action.name == "test_action"
        assert action.label == "Test Action"

    def test_has_permission_no_permission(self):
        """Test permission check with no permission required"""

        class TestAction(BaseAction):
            def apply(self, request, queryset):
                pass

        action = TestAction(view=None)
        request = HttpRequest()

        # Should return True when no permission required
        assert action.has_permission(request) is True

    def test_get_confirmation_message(self):
        """Test confirmation message generation"""

        class TestAction(BaseAction):
            confirmation_message = "Confirm {count} items"

            def apply(self, request, queryset):
                pass

        action = TestAction(view=None)
        message = action.get_confirmation_message(5)
        assert message == "Confirm 5 items"

        # Test default message
        class TestAction2(BaseAction):
            def apply(self, request, queryset):
                pass

        action2 = TestAction2(view=None)
        message = action2.get_confirmation_message(3)
        assert "3" in message


class TestDeleteSelectedAction:
    """Test DeleteSelectedAction functionality"""

    def test_initialization(self):
        """Test DeleteSelectedAction initialization"""
        action = DeleteSelectedAction(view=None)
        assert action.name == "delete_selected"
        assert action.label == "Xóa đã chọn"
        assert "xóa" in action.confirmation_message.lower()

    def test_apply_method(self, mocker):
        """Test apply method"""
        mock_queryset = mocker.Mock()
        mock_queryset.count.return_value = 3
        mock_queryset.delete.return_value = (3, {})

        mock_request = mocker.Mock()
        mock_messages = mocker.patch('minhde_django_admin_auto.mixins.actions.messages')

        action = DeleteSelectedAction(view=None)
        action.apply(mock_request, mock_queryset)

        mock_queryset.delete.assert_called_once()
        mock_messages.success.assert_called_once()


class TestMarkPaidAction:
    """Test MarkPaidAction functionality"""

    def test_initialization(self):
        """Test MarkPaidAction initialization"""
        action = MarkPaidAction(view=None)
        assert action.name == "mark_paid"
        assert action.label == "Đánh dấu đã thanh toán"

    def test_apply_method(self, mocker):
        """Test apply method"""
        mock_queryset = mocker.Mock()
        mock_queryset.update.return_value = 2

        mock_request = mocker.Mock()
        mock_messages = mocker.patch('minhde_django_admin_auto.mixins.actions.messages')

        action = MarkPaidAction(view=None)
        action.apply(mock_request, mock_queryset)

        mock_queryset.update.assert_called_once_with(status='paid')
        mock_messages.success.assert_called_once()


class TestBasePaginationMixin:
    """Test BasePaginationMixin functionality"""

    def test_initialization(self):
        """Test BasePaginationMixin initialization"""
        mixin = BasePaginationMixin()
        assert mixin.paginate_by == 20
        assert mixin.page_param == 'page'

    def test_paginate_queryset_list(self):
        """Test pagination with list"""
        mixin = BasePaginationMixin()
        mixin.request = HttpRequest()
        mixin.request.GET = {}

        data_list = list(range(1, 101))  # 100 items

        paginated = mixin.paginate_queryset(data_list)

        # Should return paginated object
        assert hasattr(paginated, 'object_list')
        assert len(paginated.object_list) == 20  # Default page size

    def test_get_pagination_context(self, mocker):
        """Test pagination context"""
        mixin = BasePaginationMixin()

        # Mock page object
        mock_page = mocker.Mock()
        mock_page.has_previous.return_value = True
        mock_page.has_next.return_value = False
        mock_page.previous_page_number.return_value = 1
        mock_page.number = 2
        mock_page.paginator.num_pages = 3

        context = mixin.get_pagination_context(mock_page)

        assert context['has_previous'] is True
        assert context['has_next'] is False
        assert context['previous_page'] == 1
        assert context['current_page'] == 2
        assert context['total_pages'] == 3


class TestBaseSearchMixin:
    """Test BaseSearchMixin functionality"""

    def test_initialization(self):
        """Test BaseSearchMixin initialization"""
        mixin = BaseSearchMixin()
        assert mixin.search_fields == []
        assert mixin.search_param == 'search'

    def test_apply_search_no_search(self):
        """Test search with no search term"""
        mixin = BaseSearchMixin()
        mixin.request = HttpRequest()
        mixin.request.GET = {}

        queryset = [1, 2, 3]
        result = mixin.apply_search(queryset)

        assert result == queryset

    def test_get_search_context(self):
        """Test search context"""
        mixin = BaseSearchMixin()
        mixin.request = HttpRequest()
        mixin.request.GET = {'search': 'test query'}

        context = mixin.get_search_context()

        assert context['value'] == 'test query'
        assert 'placeholder' in context


class TestBaseFilterMixin:
    """Test BaseFilterMixin functionality"""

    def test_initialization(self):
        """Test BaseFilterMixin initialization"""
        mixin = BaseFilterMixin()
        assert mixin.filter_fields == {}

    def test_apply_filters_no_filters(self):
        """Test filtering with no filters"""
        mixin = BaseFilterMixin()
        mixin.request = HttpRequest()
        mixin.request.GET = {}

        queryset = [1, 2, 3]
        result = mixin.apply_filters(queryset)

        assert result == queryset

    def test_get_filter_context(self):
        """Test filter context"""
        mixin = BaseFilterMixin()
        mixin.filter_fields = {'status': ['active', 'inactive']}
        mixin.request = HttpRequest()
        mixin.request.GET = {'status': 'active'}

        context = mixin.get_filter_context()

        assert 'fields' in context
        assert 'selected' in context
        assert context['selected']['status'] == 'active'