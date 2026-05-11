from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    email = models.EmailField(unique=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    def __str__(self):
        return self.email

    @property
    def is_pro(self):
        """Atalho para checar plano ativo."""
        return hasattr(self, 'subscription') and self.subscription.is_active_pro

    def get_plan_limits(self):
        from apps.billing.models import Plan
        if self.is_pro:
            return Plan.objects.get(name='pro').get_limits()
        return Plan.objects.get(name='free').get_limits()