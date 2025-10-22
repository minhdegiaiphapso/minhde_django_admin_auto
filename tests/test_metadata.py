# tests/test_metadata.py
import pytest
import tempfile
import json
import os
from minhde_django_admin_auto.metadata.loader import MetadataLoader
from minhde_django_admin_auto.config.validators import validate_admin_config, validate_config_file


class TestMetadataValidation:
    """Test metadata validation"""

    def test_validate_admin_config_valid(self):
        """Test valid admin configuration"""
        config = {
            "name": "test_config",
            "model": "auth.User"
        }

        # Should not raise exception
        assert validate_admin_config(config) is True

    def test_validate_admin_config_missing_name(self):
        """Test configuration missing required name"""
        config = {
            "model": "auth.User"
        }

        with pytest.raises(Exception):
            validate_admin_config(config)

    def test_validate_admin_config_missing_model_and_data_source(self):
        """Test configuration missing both model and data_source"""
        config = {
            "name": "test_config"
        }

        with pytest.raises(Exception):
            validate_admin_config(config)

    def test_validate_admin_config_invalid_model_format(self):
        """Test configuration with invalid model format"""
        config = {
            "name": "test_config",
            "model": "invalid_model_format"
        }

        with pytest.raises(Exception):
            validate_admin_config(config)

    def test_validate_admin_config_valid_data_source(self):
        """Test configuration with valid data source"""
        config = {
            "name": "test_config",
            "data_source": {
                "type": "list",
                "data": []
            }
        }

        assert validate_admin_config(config) is True

    def test_validate_config_file_valid(self):
        """Test valid config file"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump({
                "name": "test_config",
                "model": "auth.User"
            }, f)
            temp_file = f.name

        try:
            assert validate_config_file(temp_file) is True
        finally:
            os.unlink(temp_file)

    def test_validate_config_file_invalid_json(self):
        """Test invalid JSON file"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            f.write("invalid json content")
            temp_file = f.name

        try:
            with pytest.raises(Exception):
                validate_config_file(temp_file)
        finally:
            os.unlink(temp_file)


class TestMetadataLoader:
    """Test MetadataLoader functionality"""

    def test_initialization(self):
        """Test MetadataLoader initialization"""
        loader = MetadataLoader(config_dirs=[])
        assert loader is not None
        assert hasattr(loader, 'get_config')
        assert hasattr(loader, 'get_all_configs')

    def test_get_default_config_dirs(self):
        """Test default config directories"""
        loader = MetadataLoader()
        dirs = loader.config_dirs
        assert isinstance(dirs, list)

    def test_load_config_from_file(self):
        """Test loading config from file"""
        with tempfile.TemporaryDirectory() as temp_dir:
            config_file = os.path.join(temp_dir, "test_config.json")

            with open(config_file, 'w') as f:
                json.dump({
                    "name": "test_config",
                    "model": "auth.User",
                    "verbose_name": "Test Config"
                }, f)

            loader = MetadataLoader(config_dirs=[temp_dir])
            config = loader.get_config("test_config")

            assert config is not None
            assert config.name == "test_config"
            assert config.verbose_name == "Test Config"

    def test_get_all_configs(self):
        """Test getting all configurations"""
        with tempfile.TemporaryDirectory() as temp_dir:
            config_file = os.path.join(temp_dir, "test_config.json")

            with open(config_file, 'w') as f:
                json.dump({
                    "name": "test_config",
                    "model": "auth.User"
                }, f)

            loader = MetadataLoader(config_dirs=[temp_dir])
            all_configs = loader.get_all_configs()

            assert isinstance(all_configs, dict)
            assert "test_config" in all_configs

    def test_list_available_pages(self):
        """Test listing available pages"""
        with tempfile.TemporaryDirectory() as temp_dir:
            config_file = os.path.join(temp_dir, "test_config.json")

            with open(config_file, 'w') as f:
                json.dump({
                    "name": "test_config",
                    "model": "auth.User",
                    "verbose_name": "Test Config"
                }, f)

            loader = MetadataLoader(config_dirs=[temp_dir])
            pages = loader.list_available_pages()

            assert isinstance(pages, list)
            assert len(pages) > 0
            assert pages[0]['name'] == "test_config"
            assert pages[0]['verbose_name'] == "Test Config"