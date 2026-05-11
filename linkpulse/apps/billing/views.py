import stripe
import json
from django.conf import settings
from django.http import HttpResponse, JsonResponse
from django.views import View
from django.views.generic import TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect
from django.utils import timezone
from .models import Plan, Subscription

stripe.api_key = settings.STRIPE_SECRET_KEY


class CreateCheckoutSessionView(LoginRequiredMixin, View):
    def post(self, request):
        plan = Plan.objects.get(name=Plan.PRO)

        # Cria ou recupera customer no Stripe
        sub = getattr(request.user, 'subscription', None)
        customer_id = sub.stripe_customer_id if sub else None

        if not customer_id:
            customer = stripe.Customer.create(email=request.user.email)
            customer_id = customer.id

        session = stripe.checkout.Session.create(
            customer=customer_id,
            payment_method_types=['card'],
            line_items=[{
                'price': plan.stripe_price_id,
                'quantity': 1,
            }],
            mode='subscription',
            success_url=request.build_absolute_uri('/billing/success/'),
            cancel_url=request.build_absolute_uri('/billing/cancel/'),
            metadata={'user_id': request.user.id},
        )

        return JsonResponse({'url': session.url})


class StripeWebhookView(View):
    def post(self, request):
        payload = request.body
        sig_header = request.META.get('HTTP_STRIPE_SIGNATURE')

        try:
            event = stripe.Webhook.construct_event(
                payload, sig_header, settings.STRIPE_WEBHOOK_SECRET
            )
        except (ValueError, stripe.error.SignatureVerificationError):
            return HttpResponse(status=400)

        if event['type'] == 'checkout.session.completed':
            self._handle_checkout_completed(event['data']['object'])
        elif event['type'] == 'customer.subscription.updated':
            self._handle_subscription_updated(event['data']['object'])
        elif event['type'] == 'customer.subscription.deleted':
            self._handle_subscription_deleted(event['data']['object'])

        return HttpResponse(status=200)

    def _handle_checkout_completed(self, session):
        from apps.accounts.models import User
        user_id = session['metadata'].get('user_id')
        if not user_id:
            return

        user = User.objects.get(id=user_id)
        plan = Plan.objects.get(name=Plan.PRO)
        stripe_sub = stripe.Subscription.retrieve(session['subscription'])

        Subscription.objects.update_or_create(
            user=user,
            defaults={
                'plan': plan,
                'status': Subscription.ACTIVE,
                'stripe_subscription_id': stripe_sub.id,
                'stripe_customer_id': session['customer'],
                'current_period_end': timezone.datetime.fromtimestamp(
                    stripe_sub['current_period_end'], tz=timezone.utc
                ),
            }
        )

    def _handle_subscription_updated(self, stripe_sub):
        Subscription.objects.filter(
            stripe_subscription_id=stripe_sub['id']
        ).update(
            status=stripe_sub['status'],
            current_period_end=timezone.datetime.fromtimestamp(
                stripe_sub['current_period_end'], tz=timezone.utc
            ),
        )

    def _handle_subscription_deleted(self, stripe_sub):
        free_plan = Plan.objects.get(name=Plan.FREE)
        Subscription.objects.filter(
            stripe_subscription_id=stripe_sub['id']
        ).update(
            plan=free_plan,
            status=Subscription.CANCELED,
        )