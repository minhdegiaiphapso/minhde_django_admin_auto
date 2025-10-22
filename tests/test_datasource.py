# tests/test_datasource.py
import pytest
from minhde_django_admin_auto.datasource.registry import create_data_source
from minhde_django_admin_auto.datasource.sources import ListDataSource, DictDataSource


class TestDataSourceRegistry:
    """Test DataSourceRegistry functionality"""

    def test_create_model_data_source(self):
        """Test creating model data source"""
        config = {
            "type": "model",
            "model": "auth.User"
        }

        data_source = create_data_source(config)
        assert data_source is not None
        assert hasattr(data_source, 'get_queryset')
        assert hasattr(data_source, 'get_fields')

    def test_create_list_data_source(self):
        """Test creating list data source"""
        config = {
            "type": "list",
            "data": [
                {"id": 1, "name": "Test 1"},
                {"id": 2, "name": "Test 2"}
            ],
            "fields": ["id", "name"]
        }

        data_source = create_data_source(config)
        assert data_source is not None

        data = data_source.get_queryset(None)
        assert len(data) == 2
        assert data[0]['id'] == 1
        assert data[0]['name'] == "Test 1"

    def test_create_dict_data_source(self):
        """Test creating dict data source"""
        config = {
            "type": "dict",
            "data": {
                "field1": [1, 2, 3],
                "field2": ["A", "B", "C"]
            },
            "fields": ["field1", "field2"]
        }

        data_source = create_data_source(config)
        assert data_source is not None

        data = data_source.get_queryset(None)
        assert len(data) == 3
        assert data[0]['field1'] == 1
        assert data[0]['field2'] == "A"

    def test_create_invalid_data_source(self):
        """Test creating invalid data source"""
        config = {
            "type": "invalid_type"
        }

        with pytest.raises(Exception):
            create_data_source(config)

    def test_create_data_source_without_type(self):
        """Test creating data source without type"""
        config = {
            "model": "auth.User"
        }

        # Should default to 'model' type
        data_source = create_data_source(config)
        assert data_source is not None


class TestListDataSource:
    """Test ListDataSource functionality"""

    def setup_method(self):
        self.sample_data = [
            {"id": 1, "name": "Test 1", "status": "active"},
            {"id": 2, "name": "Test 2", "status": "inactive"},
            {"id": 3, "name": "Another Test", "status": "active"},
        ]

    def test_initialization(self):
        """Test ListDataSource initialization"""
        data_source = ListDataSource(self.sample_data)
        assert data_source.data == self.sample_data

    def test_get_queryset(self):
        """Test get_queryset method"""
        data_source = ListDataSource(self.sample_data)
        data = data_source.get_queryset(None)
        assert data == self.sample_data

    def test_get_fields_auto_infer(self):
        """Test auto field inference"""
        data_source = ListDataSource(self.sample_data)
        fields = data_source.get_fields()
        assert fields == ["id", "name", "status"]

    def test_get_fields_manual(self):
        """Test manual field specification"""
        data_source = ListDataSource(self.sample_data, fields=["id", "name"])
        fields = data_source.get_fields()
        assert fields == ["id", "name"]

    def test_filter_queryset_search(self):
        """Test search filtering"""
        data_source = ListDataSource(self.sample_data)

        # Search for "Test"
        filtered = data_source.filter_queryset(self.sample_data, {}, "Test")
        assert len(filtered) == 3

        # Search for "Another"
        filtered = data_source.filter_queryset(self.sample_data, {}, "Another")
        assert len(filtered) == 1
        assert filtered[0]['name'] == "Another Test"

    def test_filter_queryset_filters(self):
        """Test field filtering"""
        data_source = ListDataSource(self.sample_data)

        # Filter by status
        filtered = data_source.filter_queryset(self.sample_data, {"status": "active"}, "")
        assert len(filtered) == 2

        # Filter by non-existent value
        filtered = data_source.filter_queryset(self.sample_data, {"status": "unknown"}, "")
        assert len(filtered) == 0


class TestDictDataSource:
    """Test DictDataSource functionality"""

    def test_dict_of_records(self):
        """Test dict with record data"""
        data = {
            1: {"id": 1, "name": "Test 1"},
            2: {"id": 2, "name": "Test 2"},
        }

        data_source = DictDataSource(data)
        records = data_source.get_queryset(None)

        assert len(records) == 2
        assert records[0]['id'] == 1
        assert records[1]['id'] == 2

    def test_dict_of_arrays(self):
        """Test dict with array data"""
        data = {
            "id": [1, 2, 3],
            "name": ["Test 1", "Test 2", "Test 3"],
        }

        data_source = DictDataSource(data)
        records = data_source.get_queryset(None)

        assert len(records) == 3
        assert records[0]['id'] == 1
        assert records[0]['name'] == "Test 1"
        assert records[1]['id'] == 2
        assert records[1]['name'] == "Test 2"

    def test_get_fields(self):
        """Test field detection"""
        data = {
            "id": [1, 2],
            "name": ["A", "B"],
            "status": ["active", "inactive"],
        }

        data_source = DictDataSource(data)
        fields = data_source.get_fields()

        assert fields == ["id", "name", "status"]