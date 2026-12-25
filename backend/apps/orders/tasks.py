"""Thin Celery wrappers. All of them may run twice; the services make the second run harmless."""

import logging
from datetime import timedelta

from celery import shared_task
from celery.exceptions import SoftTimeLimitExceeded
from django.utils import timezone

from apps.accounts.models import SiteSettings
from apps.bots import cards, customer
from apps.bots.client import Blocked, RetryLater

from . import generation, monitor, services, subscriptions
from .models import GeneratedFile, GenerationJob, Order, Product, Status, Subscription, TopUp
from .storage import remove_files

log = logging.getLogger(__name__)


@shared_task(soft_time_limit=60, time_limit=70)
def generate_outline(order_id: int, request_id: str):
    try:
        generation.build_outline(order_id, request_id)
    except SoftTimeLimitExceeded:
        services.outline_arrived(order_id, request_id, None)


@shared_task(soft_time_limit=180, time_limit=200)
def find_sources(order_id: int, request_id: str):
    try:
        generation.look_for_sources(order_id, request_id)
    except SoftTimeLimitExceeded:
        services.sources_found(order_id, request_id, [])


@shared_task(soft_time_limit=100, time_limit=120)
def read_material(pk: int):
    generation.read_material(pk)


@shared_task(bind=True, max_retries=5)
def notify_review(self, order_id: int):
    try:
        cards.post_review(Order.objects.select_related("user", "theme").get(pk=order_id))
    except RetryLater as e:
        raise self.retry(countdown=e.after) from e


def _retry(job_id: int, order_id: int, error: str):
    delay = generation.attempt_failed(job_id, error)
    if delay is not None:
        generator(order_id).apply_async([order_id], countdown=delay)


def _generate(order_id: int, make):
    job = generation.claim(order_id)
    if not job:
        return
    try:
        make(job)
    except generation.AiError as e:
        _retry(job.pk, order_id, f"ai_{e.kind}")
    except generation.Overflow:
        _retry(job.pk, order_id, "layout")
    except SoftTimeLimitExceeded:
        _retry(job.pk, order_id, "timeout")
    except Exception:
        log.exception("file for order %s", order_id)
        _retry(job.pk, order_id, "internal")
    else:
        convert_pdf.delay(job.pk, order_id)


@shared_task(soft_time_limit=300, time_limit=320)
def generate_deck(order_id: int):
    _generate(order_id, generation.make_pptx)


@shared_task(soft_time_limit=900, time_limit=960)
def generate_work(order_id: int):
    """Coursework: about ten AI calls, so it has its own queue and does not hold up the slides."""
    _generate(order_id, generation.make_work)


def generator(order_id: int):
    return generate_work if Order.objects.values_list("product", flat=True).get(pk=order_id) == Product.COURSEWORK else generate_deck


def start_generation(order_id: int):
    generator(order_id).delay(order_id)


@shared_task(soft_time_limit=90, time_limit=100)
def convert_pdf(job_id: int, order_id: int):
    try:
        generation.finish(job_id)
    except (generation.ConvertError, SoftTimeLimitExceeded):
        _retry(job_id, order_id, "convert")
    except ValueError as e:
        _retry(job_id, order_id, str(e))
    except Exception:
        log.exception("convert for order %s", order_id)
        _retry(job_id, order_id, "internal")


@shared_task(bind=True, max_retries=5)
def send_file(self, order_id: int):
    order = Order.objects.select_related("user").get(pk=order_id)
    if order.status != Status.DONE or order.delivered:
        return
    try:
        if customer.send_deck(order):
            Order.objects.filter(pk=order_id, run=order.run).update(delivered=True)
    except Blocked:
        type(order.user).objects.filter(pk=order.user_id).update(can_write=False)  # the file stays available in the app
    except RetryLater as e:
        raise self.retry(countdown=e.after) from e


@shared_task(bind=True, max_retries=5)
def notify_customer(self, order_id: int, what: str):
    if what == "none":
        return
    order = Order.objects.select_related("user").get(pk=order_id)
    try:
        customer.tell(order, what)
    except Blocked:
        type(order.user).objects.filter(pk=order.user_id).update(can_write=False)
    except RetryLater as e:
        raise self.retry(countdown=e.after) from e


@shared_task(bind=True, max_retries=5)
def notify_operators(self, order_id: int):
    try:
        cards.post(Order.objects.select_related("user", "theme").get(pk=order_id))
    except RetryLater as e:
        raise self.retry(countdown=e.after) from e


@shared_task(bind=True, max_retries=5)
def refresh_cards(self, order_id: int):
    order = Order.objects.select_related("user", "theme").filter(pk=order_id).first()
    if not order:
        return
    try:
        cards.refresh(order)
    except RetryLater as e:
        raise self.retry(countdown=e.after) from e


@shared_task(bind=True, max_retries=5)
def notify_topup(self, pk: int):
    try:
        cards.post_topup(TopUp.objects.select_related("user").get(pk=pk))
    except RetryLater as e:
        raise self.retry(countdown=e.after) from e


@shared_task(bind=True, max_retries=5)
def tell_topup(self, pk: int):
    top = TopUp.objects.select_related("user").get(pk=pk)
    try:
        customer.tell_topup(top)
    except Blocked:
        type(top.user).objects.filter(pk=top.user_id).update(can_write=False)
    except RetryLater as e:
        raise self.retry(countdown=e.after) from e


@shared_task
def expire_orders():
    services.expire_due()
    services.cancel_forgotten()
    subscriptions.expire_requests()


@shared_task
def remind_pending():
    """Operators after 15 minutes in working hours, customers after 24 hours; each of them once."""
    now, s = timezone.now(), SiteSettings.load()
    clock = timezone.localtime().time()
    working = s.work_start <= clock < s.work_end if s.work_start < s.work_end else clock >= s.work_start or clock < s.work_end
    waiting = Order.objects.select_related("user", "theme").filter(status=Status.AWAITING_PAYMENT)
    if working:
        for o in waiting.filter(operator_reminded=False, awaiting_since__lte=now - timedelta(minutes=15)):
            if Order.objects.filter(pk=o.pk, operator_reminded=False).update(operator_reminded=True):
                cards.remind(o)
        for top in TopUp.objects.select_related("user").filter(status="pending", operator_reminded=False, created_at__lte=now - timedelta(minutes=15)):
            if TopUp.objects.filter(pk=top.pk, operator_reminded=False).update(operator_reminded=True):
                cards.post_topup(top, "⏰ 15 daqiqadan beri kutmoqda\n")
        for sub in Subscription.objects.select_related("user").filter(status="pending", operator_reminded=False, created_at__lte=now - timedelta(minutes=15)):
            if Subscription.objects.filter(pk=sub.pk, operator_reminded=False).update(operator_reminded=True):
                cards.post_sub(sub, "⏰ 15 daqiqadan beri kutmoqda\n")
    for o in waiting.filter(customer_reminded=False, awaiting_since__lte=now - timedelta(hours=24)):
        if Order.objects.filter(pk=o.pk, customer_reminded=False).update(customer_reminded=True):
            notify_customer.delay(o.pk, "unpaid")


@shared_task(bind=True, max_retries=5)
def notify_subscription(self, pk: int):
    try:
        cards.post_sub(Subscription.objects.select_related("user").get(pk=pk))
    except RetryLater as e:
        raise self.retry(countdown=e.after) from e


@shared_task(bind=True, max_retries=5)
def tell_subscription(self, pk: int, what: str):
    sub = Subscription.objects.select_related("user").get(pk=pk)
    try:
        customer.tell_sub(sub, what)
    except Blocked:
        type(sub.user).objects.filter(pk=sub.user_id).update(can_write=False)
    except RetryLater as e:
        raise self.retry(countdown=e.after) from e


@shared_task
def rotate_subscriptions():
    subscriptions.rotate()


@shared_task
def remind_subscribers():
    """Between 9:00 and 21:00 Tashkent time; every reminder once in a period."""
    if not 9 <= timezone.localtime().hour < 21:
        return
    for sub, what in subscriptions.due_reminders():
        if Subscription.objects.filter(pk=sub.pk, told=sub.told).update(told=[*sub.told, what]):
            tell_subscription.delay(sub.pk, what)


@shared_task
def rescue_stuck():
    """A worker that died mid-way, or a message lost by the broker, must not leave a paid order hanging."""
    now = timezone.now()
    for pk in Order.objects.filter(status=Status.QUEUED, queued_at__lt=now - timedelta(minutes=2)).values_list("pk", flat=True):
        start_generation(pk)
    for o in Order.objects.filter(status=Status.GENERATING):
        job = o.jobs.filter(run=o.run).order_by("-attempt").first()
        quiet = not job or (job.finished_at or job.started_at) < now - generation.job_limit(o)
        if quiet or job.status in (GenerationJob.State.RUNNING, GenerationJob.State.CONVERTING) and job.started_at < now - generation.job_limit(o):
            start_generation(o.pk)


@shared_task
def watch():
    monitor.alert()


@shared_task
def delete_old_files():
    for order_id in GeneratedFile.objects.filter(expires_at__lt=timezone.now()).values_list("order_id", flat=True).distinct():
        order = Order.objects.get(pk=order_id)
        if not order.files.filter(expires_at__gte=timezone.now()).exists():
            remove_files(order)
