from django.contrib import admin
from .models import MonitoredURL, Check, Incident


@admin.register(MonitoredURL)
class MonitoredURLAdmin(admin.ModelAdmin):
    list_display = ('name', 'url', 'user', 'status', 'last_checked', 'is_active')
    list_filter = ('status', 'is_active')


@admin.register(Check)
class CheckAdmin(admin.ModelAdmin):
    list_display = ('monitored_url', 'is_up', 'status_code', 'response_time_ms', 'checked_at')
    list_filter = ('is_up',)


@admin.register(Incident)
class IncidentAdmin(admin.ModelAdmin):
    list_display = ('monitored_url', 'status', 'started_at', 'resolved_at')