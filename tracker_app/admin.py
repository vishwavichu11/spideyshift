from django.contrib import admin
from .models import ShiftRecord


@admin.register(ShiftRecord)
class ShiftRecordAdmin(admin.ModelAdmin):
    list_display = ('shift_date', 'platform', 'zone', 'orders_count', 'bonus', 'net_profit')
    list_filter = ('platform', 'shift_date')
    search_fields = ('zone', 'platform')
    ordering = ('-shift_date', '-created_at')