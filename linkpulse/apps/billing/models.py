from django.db import models
from django.conf import settings


class Plan(models.Model):
    FREE = 'free'
    PRO = 'pro'
    NAME_CHOICES = [(FREE, 'Free'), (PRO, 'Pro')]

    name = models.CharField(max_length=20, choices=NAME_CHOICES, unique=True)
    stripe_price_id = models.CharField(max_length=100, blank=True)
    price_brl = models.DecimalField(max_digits=8, decimal_places=2, default=0)

    # Limites
    max_monitored_urls = models.IntegerField(default=5)
    max_short_links = models.IntegerField(default=10)
    check_interval_minutes = models.IntegerField(default=60)
    history_days = models.IntegerField(default=7)
    email_alerts = models.BooleanField(default=False)
    scheduled_reports = models.BooleanField(default=False)

    def get_limits(self):
        return {
            'max_monitored_urls': self.max_monitored_urls,
            'max_short_links': self.max_short_links,
            'check_interval_minutes': self.check_interval_minutes,
            'history_days': self.history_days,
            'email_alerts': self.email_alerts,
            'scheduled_reports': self.scheduled_reports,
        }

    def __str__(self):
        return self.name


class Subscription(models.Model):
    ACTIVE = 'active'
    CANCELED = 'canceled'
    PAST_DUE = 'past_due'
    TRIALING = 'trialing'
    STATUS_CHOICES = [
        (ACTIVE, 'Active'),
        (CANCELED, 'Canceled'),
        (PAST_DUE, 'Past due'),
        (TRIALING, 'Trialing'),
    ]

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='subscription')
    plan = models.ForeignKey(Plan, on_delete=models.PROTECT)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=ACTIVE)
    stripe_subscription_id = models.CharField(max_length=100, blank=True)
    stripe_customer_id = models.CharField(max_length=100, blank=True)
    current_period_end = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def is_active_pro(self):
        return self.plan.name == Plan.PRO and self.status in (self.ACTIVE, self.TRIALING)

    def __str__(self):
        return f'{self.user.email} — {self.plan.name} ({self.status})'