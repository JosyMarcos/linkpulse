import string
import random
from django.db import models
from django.conf import settings


def generate_code():
    chars = string.ascii_letters + string.digits
    return ''.join(random.choices(chars, k=6))


class ShortLink(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='short_links')
    original_url = models.URLField(max_length=2000)
    code = models.CharField(max_length=10, unique=True, default=generate_code)
    title = models.CharField(max_length=100, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.code} → {self.original_url}'

    @property
    def total_clicks(self):
        return self.clicks.count()

    def get_short_url(self, request=None):
        domain = request.get_host() if request else 'localhost:8000'
        return f'http://{domain}/s/{self.code}'


class Click(models.Model):
    short_link = models.ForeignKey(ShortLink, on_delete=models.CASCADE, related_name='clicks')
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    referer = models.URLField(blank=True)
    country = models.CharField(max_length=2, blank=True)
    clicked_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-clicked_at']

    def __str__(self):
        return f'Click em {self.short_link.code} — {self.clicked_at}'