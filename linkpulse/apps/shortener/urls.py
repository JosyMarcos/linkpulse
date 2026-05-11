from django.urls import path
from .views import RedirectView

urlpatterns = [
    path('<str:code>', RedirectView.as_view(), name='shortlink-redirect'),
]