# minhde_django_admin_auto/metadata/__init__.py
from .loader import MetadataLoader, get_loader, get_admin_config, get_available_pages

__all__ = [
    'MetadataLoader',
    'get_loader',
    'get_admin_config',
    'get_available_pages',
]