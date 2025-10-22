# minhde_django_admin_auto/config/validators.py
import json
from django.core.exceptions import ValidationError


def validate_admin_config(config):
    """
    Validate admin configuration structure
    """
    required_fields = ['name']

    for field in required_fields:
        if field not in config:
            raise ValidationError(f"Missing required field: {field}")

    # Validate that either model or data_source is provided
    if 'model' not in config and 'data_source' not in config:
        raise ValidationError("Either 'model' or 'data_source' must be provided")

    # Validate model format if provided
    if 'model' in config:
        model_path = config['model']
        if '.' not in model_path:
            raise ValidationError("Model must be in format 'app_label.ModelName'")

    # Validate data_source if provided
    if 'data_source' in config:
        data_source = config['data_source']
        if not isinstance(data_source, dict):
            raise ValidationError("Data source must be a dictionary")
        if 'type' not in data_source:
            raise ValidationError("Data source must have a 'type' field")

    # Validate table configuration
    if 'table' in config:
        table_config = config['table']
        if 'fields' in table_config and not isinstance(table_config['fields'], list):
            raise ValidationError("Table fields must be a list")

    # Validate features
    if 'features' in config:
        features = config['features']
        if not isinstance(features, dict):
            raise ValidationError("Features must be a dictionary")

    # Validate actions
    if 'actions' in config:
        actions = config['actions']
        if not isinstance(actions, list):
            raise ValidationError("Actions must be a list")

    return True


def validate_config_file(file_path):
    """
    Validate configuration file
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
        return validate_admin_config(config)
    except json.JSONDecodeError as e:
        raise ValidationError(f"Invalid JSON in config file: {e}")
    except Exception as e:
        raise ValidationError(f"Error reading config file: {e}")