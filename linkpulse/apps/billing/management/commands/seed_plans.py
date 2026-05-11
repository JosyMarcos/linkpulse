from django.core.management.base import BaseCommand
from apps.billing.models import Plan


class Command(BaseCommand):
    help = 'Cria os planos Free e Pro'

    def handle(self, *args, **kwargs):
        Plan.objects.get_or_create(
            name=Plan.FREE,
            defaults={
                'price_brl': 0,
                'max_monitored_urls': 5,
                'max_short_links': 10,
                'check_interval_minutes': 60,
                'history_days': 7,
                'email_alerts': False,
                'scheduled_reports': False,
            }
        )
        Plan.objects.get_or_create(
            name=Plan.PRO,
            defaults={
                'price_brl': 49,
                'max_monitored_urls': 50,
                'max_short_links': 0,
                'check_interval_minutes': 5,
                'history_days': 90,
                'email_alerts': True,
                'scheduled_reports': True,
            }
        )
        self.stdout.write(self.style.SUCCESS('Planos criados com sucesso.'))