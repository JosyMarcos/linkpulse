from django.db import models
from django.conf import settings


class ReportSchedule(models.Model):
    DAILY = 'daily'
    WEEKLY = 'weekly'
    MONTHLY = 'monthly'
    FREQUENCY_CHOICES = [
        (DAILY, 'Diário'),
        (WEEKLY, 'Semanal'),
        (MONTHLY, 'Mensal'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='report_schedules')
    name = models.CharField(max_length=100)
    frequency = models.CharField(max_length=10, choices=FREQUENCY_CHOICES, default=WEEKLY)
    is_active = models.BooleanField(default=True)
    send_email = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.name} ({self.frequency})'


class ReportFile(models.Model):
    PENDING = 'pending'
    DONE = 'done'
    ERROR = 'error'
    STATUS_CHOICES = [
        (PENDING, 'Pending'),
        (DONE, 'Done'),
        (ERROR, 'Error'),
    ]

    schedule = models.ForeignKey(ReportSchedule, on_delete=models.CASCADE, related_name='files')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=PENDING)
    file = models.FileField(upload_to='reports/%Y/%m/', blank=True)
    error_message = models.TextField(blank=True)
    generated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-generated_at']

    def __str__(self):
        return f'Report {self.schedule.name} — {self.generated_at}'