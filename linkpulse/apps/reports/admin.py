from django.contrib import admin
from .models import ReportSchedule, ReportFile


@admin.register(ReportSchedule)
class ReportScheduleAdmin(admin.ModelAdmin):
    list_display = ('name', 'user', 'frequency', 'is_active', 'send_email')


@admin.register(ReportFile)
class ReportFileAdmin(admin.ModelAdmin):
    list_display = ('schedule', 'status', 'generated_at')