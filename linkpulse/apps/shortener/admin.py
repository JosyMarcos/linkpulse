from django.contrib import admin
from .models import ShortLink, Click


@admin.register(ShortLink)
class ShortLinkAdmin(admin.ModelAdmin):
    list_display = ('code', 'title', 'user', 'total_clicks', 'is_active', 'created_at')
    list_filter = ('is_active',)
    search_fields = ('code', 'original_url', 'title')


@admin.register(Click)
class ClickAdmin(admin.ModelAdmin):
    list_display = ('short_link', 'ip_address', 'country', 'clicked_at')