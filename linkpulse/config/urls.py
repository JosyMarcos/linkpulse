from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('s/', include('apps.shortener.urls')),
    path('billing/', include('apps.billing.urls')),
]