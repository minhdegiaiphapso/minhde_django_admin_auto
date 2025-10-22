# minhde_django_admin_auto/formatters.py
from datetime import date, datetime
from decimal import Decimal
from django.utils.html import format_html
from django.utils.safestring import mark_safe
from django.urls import reverse
from django.contrib.humanize.templatetags.humanize import intcomma


class ColumnFormatter:
    def __init__(self):
        self.registry = {
            'money': self.money,
            'date': self.date,
            'datetime': self.datetime,
            'status': self.status,
            'boolean': self.boolean,
            'email': self.email,
            'url': self.url,
            'image': self.image,
            'choices': self.choices,
            'percentage': self.percentage,
            'progress': self.progress,
            'rating': self.rating,
            'link': self.link,
            'image_thumb': self.image_thumb,
            'json': self.json_format,
            'array': self.array_format,
        }

    def money(self, v):
        if v is None:
            return "0 ₫"
        try:
            if isinstance(v, (float, Decimal)):
                return f"{int(v):,} ₫"
            return f"{int(v):,} ₫"
        except Exception:
            return str(v)

    def date(self, v):
        if isinstance(v, (date, datetime)):
            return v.strftime("%d/%m/%Y")
        return v or "-"

    def datetime(self, v):
        if isinstance(v, (date, datetime)):
            return v.strftime("%H:%M %d/%m/%Y")
        return v or "-"

    def status(self, v):
        status_map = {
            'paid': ('badge-success', 'Đã thanh toán'),
            'pending': ('badge-warning', 'Đang chờ'),
            'processing': ('badge-info', 'Đang xử lý'),
            'cancel': ('badge-danger', 'Đã hủy'),
            'canceled': ('badge-danger', 'Đã hủy'),
            'cancelled': ('badge-danger', 'Đã hủy'),
            'completed': ('badge-success', 'Hoàn thành'),
            'active': ('badge-success', 'Đang hoạt động'),
            'inactive': ('badge-secondary', 'Không hoạt động'),
        }

        status_key = str(v).lower()
        cls, label = status_map.get(status_key, ('badge-default', str(v).capitalize()))
        return format_html('<span class="{}">{}</span>', cls, label)

    def boolean(self, v):
        if v:
            return format_html('<span class="badge badge-success">✓</span>')
        return format_html('<span class="badge badge-secondary">✗</span>')

    def email(self, v):
        if v:
            return format_html('<a href="mailto:{}">{}</a>', v, v)
        return "-"

    def url(self, v):
        if v:
            return format_html('<a href="{}" target="_blank">{}</a>', v, v)
        return "-"

    def image(self, v):
        if v:
            return format_html('<img src="{}" alt="Image" style="max-height: 50px;" />', v.url)
        return "-"

    def choices(self, v):
        return str(v).capitalize()

    def percentage(self, v):
        try:
            value = float(v)
            return f"{value:.1f}%"
        except (ValueError, TypeError):
            return f"{v}%"

    def progress(self, v):
        try:
            value = int(v)
            value = max(0, min(100, value))
            color = "success" if value > 70 else "warning" if value > 30 else "danger"
            return format_html(
                '<div class="progress">'
                '<div class="progress-bar bg-{}" style="width: {}%">{}%</div>'
                '</div>',
                color, value, value
            )
        except (ValueError, TypeError):
            return str(v)

    def rating(self, v):
        try:
            value = float(v)
            stars = "★" * int(value) + "☆" * (5 - int(value))
            return format_html('<span class="text-warning">{}</span>', stars)
        except (ValueError, TypeError):
            return str(v)

    def link(self, v):
        if v:
            return format_html('<a href="{}" target="_blank">{}</a>', v, "🔗 Xem")
        return "-"

    def image_thumb(self, v):
        if v:
            return format_html(
                '<img src="{}" alt="Thumbnail" style="max-height: 40px; max-width: 60px;" />',
                v.url if hasattr(v, 'url') else v
            )
        return "-"

    def json_format(self, v):
        import json
        try:
            if isinstance(v, str):
                parsed = json.loads(v)
                return format_html('<pre style="max-width: 200px; white-space: pre-wrap;"><code>{}</code></pre>',
                                   json.dumps(parsed, indent=2, ensure_ascii=False))
            else:
                return format_html('<pre style="max-width: 200px; white-space: pre-wrap;"><code>{}</code></pre>',
                                   json.dumps(v, indent=2, ensure_ascii=False))
        except:
            return str(v)

    def array_format(self, v):
        if isinstance(v, (list, tuple)):
            items = [str(item) for item in v]
            return format_html('<div class="badge-group">{}</div>',
                               ''.join(f'<span class="badge badge-secondary mr-1">{item}</span>' for item in items))
        return str(v)

    def format(self, field, value, field_formats: dict):
        key = field_formats.get(field)
        if key and key in self.registry:
            return self.registry[key](value)
        return value