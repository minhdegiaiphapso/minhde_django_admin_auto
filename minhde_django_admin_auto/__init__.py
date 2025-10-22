# minhde_django_admin_auto/__init__.py
__version__ = "1.0.0"
__all__ = [
    'BaseAdminPage',
    'MetadataAdminPage',
    'DynamicAdminView',
    'ColumnFormatter',
    'DataSourceRegistry',
    'create_data_source',
    'get_admin_config',
    'get_available_pages',

]

default_app_config = 'minhde_django_admin_auto.apps.MinhdeAdminAutoConfig'