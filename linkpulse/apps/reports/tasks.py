from celery import shared_task


@shared_task
def generate_report(schedule_id):
    from apps.reports.models import ReportSchedule, ReportFile
    from apps.monitor.models import MonitoredURL, Check
    from apps.shortener.models import ShortLink
    from django.utils import timezone
    from django.template.loader import render_to_string
    import weasyprint
    import tempfile
    import os
    from django.core.files.base import ContentFile

    try:
        schedule = ReportSchedule.objects.get(id=schedule_id)
        report_file = ReportFile.objects.create(schedule=schedule, status=ReportFile.PENDING)

        user = schedule.user
        now = timezone.now()

        # Dados para o relatório
        monitored_urls = MonitoredURL.objects.filter(user=user)
        short_links = ShortLink.objects.filter(user=user)

        context = {
            'user': user,
            'schedule': schedule,
            'generated_at': now,
            'monitored_urls': monitored_urls,
            'short_links': short_links,
            'total_urls': monitored_urls.count(),
            'urls_up': monitored_urls.filter(status='up').count(),
            'urls_down': monitored_urls.filter(status='down').count(),
            'total_links': short_links.count(),
            'total_clicks': sum(l.total_clicks for l in short_links),
        }

        html = render_to_string('reports/report.html', context)
        pdf_bytes = weasyprint.HTML(string=html).write_pdf()

        filename = f'report_{schedule.id}_{now.strftime("%Y%m%d_%H%M")}.pdf'
        report_file.file.save(filename, ContentFile(pdf_bytes))
        report_file.status = ReportFile.DONE
        report_file.save()

    except Exception as e:
        if 'report_file' in locals():
            report_file.status = ReportFile.ERROR
            report_file.error_message = str(e)
            report_file.save()
        raise