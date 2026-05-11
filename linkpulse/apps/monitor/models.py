from django.db import models
from django.conf import settings


class MonitoredURL(models.Model):
    UP = 'up'
    DOWN = 'down'
    UNKNOWN = 'unknown'
    STATUS_CHOICES = [(UP, 'Up'), (DOWN, 'Down'), (UNKNOWN, 'Unknown')]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='monitored_urls')
    url = models.URLField(max_length=500)
    name = models.CharField(max_length=100)
    is_active = models.BooleanField(default=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=UNKNOWN)
    last_checked = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.name} ({self.url})'

    @property
    def is_up(self):
        return self.status == self.UP


class Check(models.Model):
    monitored_url = models.ForeignKey(MonitoredURL, on_delete=models.CASCADE, related_name='checks')
    status_code = models.IntegerField(null=True, blank=True)
    response_time_ms = models.IntegerField(null=True, blank=True)
    is_up = models.BooleanField()
    error_message = models.TextField(blank=True)
    checked_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-checked_at']

    def __str__(self):
        return f'{self.monitored_url.name} — {"UP" if self.is_up else "DOWN"} em {self.checked_at}'


class Incident(models.Model):
    OPEN = 'open'
    RESOLVED = 'resolved'
    STATUS_CHOICES = [(OPEN, 'Open'), (RESOLVED, 'Resolved')]

    monitored_url = models.ForeignKey(MonitoredURL, on_delete=models.CASCADE, related_name='incidents')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=OPEN)
    started_at = models.DateTimeField(auto_now_add=True)
    resolved_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f'Incident {self.monitored_url.name} — {self.status}'