class PlanLimitMixin:
    """Mixin para views que precisam checar limites do plano."""

    def check_url_limit(self, user):
        limits = user.get_plan_limits()
        current = user.monitored_urls.filter(is_active=True).count()
        return current < limits['max_monitored_urls']

    def check_shortlink_limit(self, user):
        limits = user.get_plan_limits()
        max_links = limits['max_short_links']
        if max_links == 0:
            return True  # ilimitado
        current = user.short_links.count()
        return current < max_links