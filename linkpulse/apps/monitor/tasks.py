import requests
import time
from celery import shared_task
from django.utils import timezone


@shared_task
def check_url(monitored_url_id):
    from apps.monitor.models import MonitoredURL, Check, Incident

    try:
        monitored_url = MonitoredURL.objects.get(id=monitored_url_id, is_active=True)
    except MonitoredURL.DoesNotExist:
        return

    start = time.time()
    is_up = False
    status_code = None
    error_message = ''

    try:
        response = requests.get(monitored_url.url, timeout=10)
        status_code = response.status_code
        is_up = response.status_code < 400
    except requests.RequestException as e:
        error_message = str(e)

    response_time_ms = int((time.time() - start) * 1000)

    Check.objects.create(
        monitored_url=monitored_url,
        status_code=status_code,
        response_time_ms=response_time_ms,
        is_up=is_up,
        error_message=error_message,
    )

    previous_status = monitored_url.status
    monitored_url.status = MonitoredURL.UP if is_up else MonitoredURL.DOWN
    monitored_url.last_checked = timezone.now()
    monitored_url.save(update_fields=['status', 'last_checked'])

    # Abrir incidente se caiu
    if previous_status != MonitoredURL.DOWN and not is_up:
        Incident.objects.create(monitored_url=monitored_url)

    # Resolver incidente se voltou
    if previous_status == MonitoredURL.DOWN and is_up:
        Incident.objects.filter(
            monitored_url=monitored_url,
            status=Incident.OPEN
        ).update(status=Incident.RESOLVED, resolved_at=timezone.now())


@shared_task
def schedule_all_checks():
    """Dispara check_url para todas as URLs ativas."""
    from apps.monitor.models import MonitoredURL

    for url in MonitoredURL.objects.filter(is_active=True):
        check_url.delay(url.id)