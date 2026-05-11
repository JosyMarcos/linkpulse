from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView, CreateView
from django.urls import reverse_lazy
from django.contrib.auth import login
from .forms import RegisterForm


class RegisterView(CreateView):
    form_class = RegisterForm
    template_name = 'accounts/register.html'
    success_url = reverse_lazy('dashboard')

    def form_valid(self, form):
        response = super().form_valid(form)
        login(self.request, self.object)
        # Cria subscription Free automaticamente
        from apps.billing.models import Plan, Subscription
        free_plan = Plan.objects.get(name=Plan.FREE)
        Subscription.objects.get_or_create(
            user=self.object,
            defaults={'plan': free_plan, 'status': Subscription.ACTIVE}
        )
        return response


class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'accounts/dashboard.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        user = self.request.user
        ctx['monitored_urls'] = user.monitored_urls.all()[:5]
        ctx['short_links'] = user.short_links.all()[:5]
        ctx['is_pro'] = user.is_pro
        ctx['plan_limits'] = user.get_plan_limits()
        return ctx