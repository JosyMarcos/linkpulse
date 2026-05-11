from django.shortcuts import get_object_or_404, redirect
from django.views import View
from .models import ShortLink, Click


class RedirectView(View):
    def get(self, request, code):
        link = get_object_or_404(ShortLink, code=code, is_active=True)

        Click.objects.create(
            short_link=link,
            ip_address=request.META.get('REMOTE_ADDR'),
            user_agent=request.META.get('HTTP_USER_AGENT', ''),
            referer=request.META.get('HTTP_REFERER', ''),
        )

        return redirect(link.original_url)