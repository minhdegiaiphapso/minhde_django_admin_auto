# tests/conftest.py




# Các import khác
import pytest
from django.contrib.auth.models import User
from django.test import Client, RequestFactory
from minhde_django_admin_auto.base_view import BaseAdminPage


@pytest.fixture
def user():
    """Create a test user"""
    return User.objects.create_user(
        username='testuser',
        email='de.huynh@minhde.com',
        password='testpass123'
    )


@pytest.fixture
def staff_user():
    """Create a test staff user"""
    return User.objects.create_user(
        username='staffuser',
        email='de.huynh@minhde.com',
        password='testpass123',
        is_staff=True
    )


@pytest.fixture
def request_factory():
    """Request factory fixture"""
    return RequestFactory()


@pytest.fixture
def base_admin_page():
    """Base admin page fixture"""

    class TestAdminPage(BaseAdminPage):
        page_title = "Test Admin Page"

        def get_queryset(self):
            return []

    return TestAdminPage


@pytest.fixture
def sample_data():
    """Sample data for testing"""
    return [
        {'id': 1, 'name': 'Test 1', 'status': 'active', 'amount': 1000},
        {'id': 2, 'name': 'Test 2', 'status': 'inactive', 'amount': 2000},
        {'id': 3, 'name': 'Test 3', 'status': 'pending', 'amount': 3000},
    ]

