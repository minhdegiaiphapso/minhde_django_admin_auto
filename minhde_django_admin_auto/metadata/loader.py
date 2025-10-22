# minhde_django_admin_auto/metadata/loader.py
import os
import json
import glob
from django.conf import settings
from django.core.exceptions import ImproperlyConfigured
from ..config.base import AdminConfig


class MetadataLoader:
    """
    Load admin configurations from metadata files
    """

    def __init__(self, config_dirs=None):
        self.config_dirs = config_dirs or self.get_default_config_dirs()
        self._configs = {}
        self._load_all_configs()

    def get_default_config_dirs(self):
        """Get default configuration directories"""
        dirs = []

        # Project-level configs
        if hasattr(settings, 'BASE_DIR'):
            project_config_dir = os.path.join(settings.BASE_DIR, 'config', 'minhde_admin_auto')
            if os.path.exists(project_config_dir):
                dirs.append(project_config_dir)

        # App-level configs
        for app in settings.INSTALLED_APPS:
            try:
                app_module = __import__(app)
                app_path = os.path.dirname(app_module.__file__)
                config_dir = os.path.join(app_path, 'admin_config')
                if os.path.exists(config_dir):
                    dirs.append(config_dir)
            except (ImportError, AttributeError):
                continue

        # Module configs
        module_config_dir = os.path.join(os.path.dirname(__file__), 'examples')
        dirs.append(module_config_dir)

        return dirs

    def _load_all_configs(self):
        """Load all configuration files from directories"""
        for config_dir in self.config_dirs:
            if not os.path.exists(config_dir):
                continue

            json_files = glob.glob(os.path.join(config_dir, "*.json"))
            for json_file in json_files:
                try:
                    with open(json_file, 'r', encoding='utf-8') as f:
                        config_data = json.load(f)

                    config_name = config_data['name']
                    self._configs[config_name] = {
                        'config': AdminConfig(config_data),
                        'file': json_file,
                        'source': config_dir
                    }

                except Exception as e:
                    print(f"Warning: Could not load config from {json_file}: {e}")

    def get_config(self, name):
        """Get configuration by name"""
        return self._configs.get(name, {}).get('config')

    def get_all_configs(self):
        """Get all loaded configurations"""
        return {name: data['config'] for name, data in self._configs.items()}

    def list_available_pages(self):
        """List all available admin pages"""
        pages = []
        for name, config_data in self._configs.items():
            config = config_data['config']
            pages.append({
                'name': name,
                'verbose_name': config.verbose_name,
                'model': getattr(config, 'model', None),
                'source': config_data['source'],
                'features': getattr(config, 'features', {}),
                'ui': getattr(config, 'ui', {})
            })
        return pages


# Global loader instance
_loader = None


def get_loader():
    """Get or create global metadata loader"""
    global _loader
    if _loader is None:
        _loader = MetadataLoader()
    return _loader


def get_admin_config(name):
    """Get admin configuration by name"""
    return get_loader().get_config(name)


def get_available_pages():
    """Get list of all available admin pages"""
    return get_loader().list_available_pages()