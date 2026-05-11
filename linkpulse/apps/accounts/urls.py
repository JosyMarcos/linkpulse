from django.urls import path
from .views import DashboardView, RegisterView

urlpatterns = [
    path('', RegisterView.as_view(), name='home'),
    path('dashboard/', DashboardView.as_view(), name='dashboard'),
]