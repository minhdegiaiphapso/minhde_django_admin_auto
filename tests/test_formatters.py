# tests/test_formatters.py
import pytest
from datetime import date, datetime
from decimal import Decimal
from minhde_django_admin_auto.formatters import ColumnFormatter


class TestColumnFormatter:
    """Test ColumnFormatter functionality"""

    def setup_method(self):
        self.formatter = ColumnFormatter()

    def test_money_formatting(self):
        """Test money formatting"""
        # Integer value
        result = self.formatter.money(1000000)
        assert result == "1,000,000 ₫"

        # Float value
        result = self.formatter.money(1500000.50)
        assert "1,500,000 ₫" in result

        # Decimal value
        result = self.formatter.money(Decimal('2000000.75'))
        assert "2,000,000 ₫" in result

        # None value
        result = self.formatter.money(None)
        assert result == "0 ₫"

        # String value
        result = self.formatter.money("invalid")
        assert result == "invalid"

    def test_date_formatting(self):
        """Test date formatting"""
        # Date object
        test_date = date(2024, 1, 15)
        result = self.formatter.date(test_date)
        assert result == "15/01/2024"

        # Datetime object
        test_datetime = datetime(2024, 1, 15, 10, 30, 0)
        result = self.formatter.date(test_datetime)
        assert result == "15/01/2024"

        # None value
        result = self.formatter.date(None)
        assert result == "-"

        # String value
        result = self.formatter.date("2024-01-15")
        assert result == "2024-01-15"

    def test_datetime_formatting(self):
        """Test datetime formatting"""
        # Datetime object
        test_datetime = datetime(2024, 1, 15, 14, 30, 45)
        result = self.formatter.datetime(test_datetime)
        assert result == "14:30 15/01/2024"

        # Date object
        test_date = date(2024, 1, 15)
        result = self.formatter.datetime(test_date)
        assert result == "00:00 15/01/2024"

        # None value
        result = self.formatter.datetime(None)
        assert result == "-"

    def test_status_formatting(self):
        """Test status formatting"""
        # Paid status
        result = self.formatter.status('paid')
        assert 'badge-success' in result
        assert 'Đã thanh toán' in result

        # Pending status
        result = self.formatter.status('pending')
        assert 'badge-warning' in result
        assert 'Đang chờ' in result

        # Canceled status
        result = self.formatter.status('canceled')
        assert 'badge-danger' in result
        assert 'Đã hủy' in result

        # Unknown status
        result = self.formatter.status('unknown')
        assert 'badge-default' in result
        assert 'Unknown' in result

    def test_boolean_formatting(self):
        """Test boolean formatting"""
        # True value
        result = self.formatter.boolean(True)
        assert 'badge-success' in result
        assert '✓' in result

        # False value
        result = self.formatter.boolean(False)
        assert 'badge-secondary' in result
        assert '✗' in result

    def test_percentage_formatting(self):
        """Test percentage formatting"""
        # Float value
        result = self.formatter.percentage(25.5)
        assert result == "25.5%"

        # Integer value
        result = self.formatter.percentage(100)
        assert result == "100.0%"

        # String value
        result = self.formatter.percentage("50")
        assert result == "50%"

    def test_format_method(self):
        """Test the main format method"""
        field_formats = {
            'amount': 'money',
            'created_at': 'date',
            'status': 'status'
        }

        # Money format
        result = self.formatter.format('amount', 1000000, field_formats)
        assert "1,000,000 ₫" in result

        # Date format
        test_date = date(2024, 1, 15)
        result = self.formatter.format('created_at', test_date, field_formats)
        assert "15/01/2024" in result

        # Status format
        result = self.formatter.format('status', 'paid', field_formats)
        assert 'badge-success' in result

        # No format specified
        result = self.formatter.format('name', 'Test Name', field_formats)
        assert result == "Test Name"

        # Unknown format
        result = self.formatter.format('unknown_field', 'value', {'unknown_field': 'unknown_format'})
        assert result == "value"

    def test_custom_formatter_registration(self):
        """Test custom formatter registration"""

        def custom_formatter(value):
            return f"🎯 {value}"

        # Register custom formatter
        self.formatter.registry['custom'] = custom_formatter

        # Test custom formatter
        result = self.formatter.format('test_field', 'value', {'test_field': 'custom'})
        assert result == "🎯 value"