import uuid

from django.db import models
from django.db.models import Q

from apps.accounts.models import Customer, Operator
from apps.catalog.models import Theme


class Status(models.TextChoices):
    DRAFT = "draft", "Qoralama"
    OUTLINE_READY = "outline_ready", "Reja tayyor"
    AWAITING_PAYMENT = "awaiting_payment", "To‘lov kutilmoqda"
    QUEUED = "queued", "Navbatda"
    GENERATING = "generating", "Tayyorlanmoqda"
    REVIEW = "review", "Tekshiruvda"
    PREVIEW = "preview", "Ko‘rishga tayyor"  # the free first deck: pictures only until it is paid
    DONE = "done", "Tayyor"
    FAILED = "failed", "Xato"
    REJECTED = "rejected", "Rad etildi"
    EXPIRED = "expired", "Muddati o‘tdi"
    REFUNDED = "refunded", "Pul qaytarildi"
    CANCELLED = "cancelled", "Bekor qilindi"


class DeckLanguage(models.TextChoices):
    UZ_LATN = "uz-Latn", "O‘zbek (lotin)"
    UZ_CYRL = "uz-Cyrl", "O‘zbek (kirill)"
    RU = "ru", "Rus"
    EN = "en", "Ingliz"


class Product(models.TextChoices):
    SLIDES = "slides", "Taqdimot"
    COURSEWORK = "coursework", "Kurs ishi"


class Format(models.TextChoices):
    DOCX = "docx", "DOCX"
    PPTX = "pptx", "PPTX"
    PDF = "pdf", "PDF"


class Actor(models.TextChoices):
    CUSTOMER = "customer", "Mijoz"
    OPERATOR = "operator", "Operator"
    SYSTEM = "system", "Tizim"


class Order(models.Model):
    public_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    number = models.PositiveIntegerField(unique=True, null=True, editable=False, verbose_name="raqam")  # from a PostgreSQL sequence, given at checkout
    user = models.ForeignKey(Customer, models.PROTECT, related_name="orders", verbose_name="mijoz")
    product = models.CharField(max_length=12, choices=Product, default=Product.SLIDES, verbose_name="mahsulot")
    subject = models.CharField(max_length=100, verbose_name="fan")
    topic = models.CharField(max_length=250, verbose_name="mavzu")
    slides_count = models.PositiveSmallIntegerField(default=10, verbose_name="slayd yoki bet")  # pages for a coursework
    work = models.JSONField(default=dict, blank=True)  # coursework only: kind, glossary, appendix and the title page
    language = models.CharField(max_length=8, choices=DeckLanguage, default=DeckLanguage.UZ_LATN, verbose_name="til")
    output_format = models.CharField(max_length=4, choices=Format, default=Format.PPTX, verbose_name="fayl turi")
    extra = models.CharField(max_length=1000, blank=True, verbose_name="qo‘shimcha talab")
    theme = models.ForeignKey(Theme, models.PROTECT, null=True, blank=True, verbose_name="dizayn")
    theme_version = models.PositiveSmallIntegerField(null=True, blank=True)
    price = models.PositiveIntegerField(null=True, blank=True, verbose_name="narx, so‘m")  # so'm, frozen at checkout; 0 for the free one and for a plan
    subscription = models.ForeignKey("Subscription", models.PROTECT, null=True, blank=True, related_name="orders", verbose_name="obuna")  # set when a plan pays
    status = models.CharField(max_length=16, choices=Status, default=Status.DRAFT, verbose_name="holat")
    awaiting_since = models.DateTimeField(null=True, blank=True, verbose_name="to‘lov kutilgan vaqt")
    run = models.PositiveSmallIntegerField(default=0, verbose_name="nechanchi tayyorlash")  # grows each time the order is queued again
    queued_at = models.DateTimeField(null=True, blank=True, verbose_name="navbatga tushgan vaqt")
    operator_reminded = models.BooleanField(default=False)
    customer_reminded = models.BooleanField(default=False)
    preview_pages = models.PositiveSmallIntegerField(default=0, editable=False)  # marked pictures in the storage
    delivered = models.BooleanField(default=False, verbose_name="fayl yetkazildi")  # the file reached the chat
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="yaratilgan vaqt")
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["user", "status"]), models.Index(fields=["status", "awaiting_since"])]
        verbose_name, verbose_name_plural = "buyurtma", "buyurtmalar"

    @property
    def is_work(self) -> bool:
        return self.product == Product.COURSEWORK

    @property
    def code(self) -> str:
        return f"{'KI' if self.is_work else 'SL'}-{self.number}" if self.number else ""

    def __str__(self):
        return self.code or f"Qoralama {self.pk}"


class Outline(models.Model):
    class State(models.TextChoices):
        EMPTY = "empty"
        PENDING = "pending"
        READY = "ready"
        FAILED = "failed"
        REFUSED = "refused"

    order = models.OneToOneField(Order, models.CASCADE, related_name="outline")
    items = models.JSONField(default=list)  # [{id, title, body, layout}]; for a coursework layout is the kind of the row
    status = models.CharField(max_length=8, choices=State, default=State.EMPTY)
    sources = models.JSONField(default=list)  # coursework: [{group, text, url, off}], found before the payment
    sources_state = models.CharField(max_length=8, blank=True)  # "" | pending | ready
    regenerations = models.PositiveSmallIntegerField(default=0)
    request_id = models.UUIDField(null=True, blank=True)  # a late answer to an old request is ignored
    requested_at = models.DateTimeField(null=True, blank=True)
    approved_at = models.DateTimeField(null=True, blank=True)


class Payment(models.Model):
    class State(models.TextChoices):
        PENDING = "pending", "Kutilmoqda"
        CONFIRMED = "confirmed", "Tasdiqlandi"
        REJECTED = "rejected", "Rad etildi"
        VOID = "void", "Bekor"
        REFUNDED = "refunded", "Qaytarildi"

    order = models.ForeignKey(Order, models.PROTECT, related_name="payments")
    provider = models.CharField(max_length=20, default="manual_admin", verbose_name="usul")
    amount = models.PositiveIntegerField(verbose_name="summa, so‘m")
    status = models.CharField(max_length=10, choices=State, default=State.PENDING, verbose_name="holat")
    operator = models.ForeignKey(Operator, models.PROTECT, null=True, blank=True, verbose_name="operator")
    decided_at = models.DateTimeField(null=True, blank=True, verbose_name="qaror vaqti")
    reject_reason = models.CharField(max_length=300, blank=True, verbose_name="sabab")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="yaratilgan vaqt")

    class Meta:
        verbose_name, verbose_name_plural = "to‘lov", "to‘lovlar"
        constraints = [models.UniqueConstraint(fields=["order"], condition=Q(status__in=["pending", "confirmed"]), name="one_active_payment")]


class FreeDeck(models.Model):
    """The first presentation is made for free, once per Telegram account; its file opens after a payment. Only a keyed hash is kept, so deleting
    personal data removes the person but does not give the free one back."""

    person = models.CharField(max_length=64, unique=True)
    order = models.OneToOneField(Order, models.SET_NULL, null=True, verbose_name="buyurtma")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="vaqti")

    class Meta:
        verbose_name, verbose_name_plural = "bepul taqdimot", "bepul taqdimotlar"


class GenerationJob(models.Model):
    class State(models.TextChoices):
        RUNNING = "running"
        CONVERTING = "converting"
        DONE = "done"
        FAILED = "failed"

    order = models.ForeignKey(Order, models.CASCADE, related_name="jobs")
    attempt = models.PositiveSmallIntegerField(verbose_name="urinish")
    run = models.PositiveSmallIntegerField(verbose_name="tayyorlash")
    status = models.CharField(max_length=10, choices=State, default=State.RUNNING, verbose_name="holat")
    error_code = models.CharField(max_length=40, blank=True, verbose_name="xato kodi")
    deck = models.JSONField(null=True, blank=True)  # checked slides; the next attempt does not pay for them again
    pptx_key = models.CharField(max_length=200, blank=True)
    tokens_in = models.PositiveIntegerField(default=0, verbose_name="token, kirish")
    tokens_out = models.PositiveIntegerField(default=0, verbose_name="token, chiqish")
    cost = models.DecimalField(max_digits=9, decimal_places=6, default=0, verbose_name="xarajat, $")  # USD
    started_at = models.DateTimeField(verbose_name="boshlandi")
    finished_at = models.DateTimeField(null=True, blank=True, verbose_name="tugadi")

    class Meta:
        constraints = [models.UniqueConstraint(fields=["order", "attempt"], name="one_job_per_attempt")]
        verbose_name, verbose_name_plural = "generatsiya", "generatsiyalar"


class AiCall(models.Model):
    """Every call, outlines included: the daily spending limit is counted from here."""

    order = models.ForeignKey(Order, models.SET_NULL, null=True)
    task = models.CharField(max_length=10)
    model = models.CharField(max_length=60)
    tokens_in = models.PositiveIntegerField()
    tokens_out = models.PositiveIntegerField()
    cost = models.DecimalField(max_digits=9, decimal_places=6)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)


class GeneratedFile(models.Model):
    order = models.ForeignKey(Order, models.CASCADE, related_name="files")
    format = models.CharField(max_length=4, choices=Format)
    storage_key = models.CharField(max_length=200)
    size = models.PositiveIntegerField()
    sha256 = models.CharField(max_length=64)
    run = models.PositiveSmallIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()

    class Meta:
        constraints = [models.UniqueConstraint(fields=["order", "run", "format"], name="one_file_per_run")]


class StatusLog(models.Model):
    order = models.ForeignKey(Order, models.CASCADE, related_name="log")
    from_status = models.CharField(max_length=16, verbose_name="oldingi holat")
    to_status = models.CharField(max_length=16, verbose_name="yangi holat")
    actor_type = models.CharField(max_length=8, choices=Actor, verbose_name="kim")
    actor_id = models.BigIntegerField(null=True, blank=True, verbose_name="ID")
    reason = models.CharField(max_length=300, blank=True, verbose_name="izoh")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="vaqti")

    class Meta:
        ordering = ["id"]
        verbose_name, verbose_name_plural = "jurnal yozuvi", "buyurtma jurnali"

    def save(self, *args, **kwargs):
        if self.pk:
            raise TypeError("the status log is append-only")
        super().save(*args, **kwargs)


class Event(models.Model):
    user = models.ForeignKey(Customer, models.SET_NULL, null=True, verbose_name="mijoz")
    order = models.ForeignKey(Order, models.SET_NULL, null=True, verbose_name="buyurtma")
    name = models.CharField(max_length=30, verbose_name="voqea")
    data = models.JSONField(default=dict, verbose_name="tafsilot")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="vaqti")

    class Meta:
        indexes = [models.Index(fields=["name", "created_at"]), models.Index(fields=["user", "name", "created_at"])]
        verbose_name, verbose_name_plural = "voqea", "voqealar"


class OperatorCard(models.Model):
    """Where the bot posted an order, so that every copy changes together with its status."""

    order = models.ForeignKey(Order, models.CASCADE, related_name="cards")
    chat_id = models.BigIntegerField()
    message_id = models.BigIntegerField()

    class Meta:
        constraints = [models.UniqueConstraint(fields=["chat_id", "message_id"], name="one_card_message")]


class TopUp(models.Model):
    """A request to add money. It counts only after an operator has seen the money on the bank account."""

    class State(models.TextChoices):
        PENDING = "pending", "Kutilmoqda"
        CONFIRMED = "confirmed", "Tasdiqlandi"
        REJECTED = "rejected", "Rad etildi"
        VOID = "void", "Bekor"

    user = models.ForeignKey(Customer, models.PROTECT, related_name="topups", verbose_name="mijoz")
    amount = models.PositiveIntegerField("summa, so‘m")
    status = models.CharField(max_length=10, choices=State, default=State.PENDING, verbose_name="holat")
    operator = models.ForeignKey(Operator, models.PROTECT, null=True, blank=True, verbose_name="operator")
    decided_at = models.DateTimeField(null=True, blank=True, verbose_name="qaror vaqti")
    reject_reason = models.CharField(max_length=300, blank=True, verbose_name="sabab")
    operator_reminded = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="so‘ralgan vaqt")

    class Meta:
        ordering = ["-id"]
        verbose_name, verbose_name_plural = "balans to‘ldirish", "balans to‘ldirishlar"
        constraints = [models.UniqueConstraint(fields=["user"], condition=Q(status="pending"), name="one_pending_topup")]

    @property
    def code(self) -> str:
        return f"HT-{1000 + self.pk}"

    def __str__(self):
        return self.code


class BalanceEntry(models.Model):
    """Every change of a balance. The sum of a customer's entries always equals Customer.balance."""

    class Kind(models.TextChoices):
        TOPUP = "topup", "To‘ldirildi"
        ORDER = "order", "Buyurtma to‘landi"
        REFUND = "refund", "Pul qaytdi"
        PLAN = "plan", "Obuna olindi"
        PAYOUT = "payout", "Mijozga qaytarildi"

    user = models.ForeignKey(Customer, models.PROTECT, related_name="entries", verbose_name="mijoz")
    kind = models.CharField(max_length=8, choices=Kind, verbose_name="turi")
    amount = models.IntegerField(verbose_name="summa, so‘m")  # so'm; minus means spent
    order = models.ForeignKey(Order, models.PROTECT, null=True, related_name="+", verbose_name="buyurtma")
    subscription = models.ForeignKey("Subscription", models.PROTECT, null=True, related_name="+", verbose_name="obuna")
    topup = models.OneToOneField(TopUp, models.PROTECT, null=True, related_name="entry", verbose_name="to‘ldirish")
    operator = models.ForeignKey(Operator, models.PROTECT, null=True, verbose_name="operator")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="vaqti")

    class Meta:
        ordering = ["-id"]
        verbose_name, verbose_name_plural = "balans yozuvi", "balans tarixi"

    def save(self, *args, **kwargs):
        if self.pk:
            raise TypeError("the balance history is append-only")
        super().save(*args, **kwargs)


class Plan(models.Model):
    code = models.SlugField(unique=True)
    name = models.CharField("nomi", max_length=30)
    price = models.PositiveIntegerField("narxi, so‘m")
    days = models.PositiveSmallIntegerField("kun", default=30)
    slide_limit = models.PositiveSmallIntegerField("slayd limiti")
    includes_premium = models.BooleanField("premium dizayn kiradi", default=False)
    is_active = models.BooleanField("sotuvda", default=True)
    sort = models.PositiveSmallIntegerField("tartib", default=0)

    class Meta:
        ordering = ["sort", "price"]
        verbose_name, verbose_name_plural = "tarif", "tariflar"

    def __str__(self):
        return self.name


class Subscription(models.Model):
    """One paid period. Price, limit and rights are copied from the plan at the request, so a later change never touches it."""

    class State(models.TextChoices):
        PENDING = "pending", "To‘lov kutilmoqda"
        SCHEDULED = "scheduled", "Navbatdagi davr"
        ACTIVE = "active", "Faol"
        ENDED = "ended", "Tugagan"
        REJECTED = "rejected", "Rad etildi"
        EXPIRED = "expired_request", "So‘rov muddati o‘tdi"
        CANCELLED = "cancelled", "Bekor qilindi"
        REFUNDED = "refunded", "Pul qaytarildi"

    public_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    user = models.ForeignKey(Customer, models.PROTECT, related_name="subscriptions", verbose_name="mijoz")
    plan = models.ForeignKey(Plan, models.PROTECT, verbose_name="tarif")
    name = models.CharField(max_length=30, verbose_name="tarif nomi")
    price = models.PositiveIntegerField(verbose_name="narx, so‘m")
    days = models.PositiveSmallIntegerField()
    slide_limit = models.PositiveSmallIntegerField(verbose_name="slayd limiti")
    includes_premium = models.BooleanField()
    status = models.CharField(max_length=16, choices=State, default=State.PENDING, verbose_name="holat")
    from_balance = models.BooleanField(default=False, verbose_name="balansdan olingan")
    granted = models.PositiveSmallIntegerField(default=0, verbose_name="qo‘shimcha berilgan")
    reserved = models.PositiveSmallIntegerField(default=0, verbose_name="band qilingan")
    committed = models.PositiveSmallIntegerField(default=0, verbose_name="ishlatilgan")
    starts_at = models.DateTimeField(null=True, blank=True, verbose_name="boshlanishi")
    ends_at = models.DateTimeField(null=True, blank=True, verbose_name="tugashi")
    operator = models.ForeignKey(Operator, models.PROTECT, null=True, blank=True, verbose_name="operator")
    decided_at = models.DateTimeField(null=True, blank=True, verbose_name="qaror vaqti")
    reject_reason = models.CharField(max_length=300, blank=True)
    operator_reminded = models.BooleanField(default=False)
    told = models.JSONField(default=list, blank=True)  # reminders already sent in this period
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="so‘ralgan vaqt")

    class Meta:
        ordering = ["-id"]
        verbose_name, verbose_name_plural = "obuna", "obunalar"
        constraints = [
            *[models.UniqueConstraint(fields=["user"], condition=Q(status=s), name=f"one_{s}_subscription") for s in ("pending", "scheduled", "active")],
            models.CheckConstraint(condition=Q(slide_limit__gte=models.F("reserved") + models.F("committed") - models.F("granted")), name="usage_within_limit"),
        ]

    @property
    def code(self) -> str:
        return f"OB-{1000 + self.pk}"

    @property
    def limit(self) -> int:
        return self.slide_limit + self.granted

    @property
    def remaining(self) -> int:
        return self.limit - self.reserved - self.committed

    def __str__(self):
        return f"{self.code} · {self.name}"


class UsageEntry(models.Model):
    """The journal of slides. An order is reserved, committed, released and returned at most once each."""

    class Kind(models.TextChoices):
        RESERVE = "reserve", "Band qilindi"
        COMMIT = "commit", "Yechildi"
        RELEASE = "release", "Band ochildi"
        RETURN = "return", "Qaytarildi"
        GRANT = "grant", "Qo‘shimcha berildi"

    subscription = models.ForeignKey(Subscription, models.PROTECT, related_name="entries")
    order = models.ForeignKey(Order, models.SET_NULL, null=True, related_name="usage", verbose_name="buyurtma")
    kind = models.CharField(max_length=8, choices=Kind, verbose_name="turi")
    amount = models.PositiveSmallIntegerField(verbose_name="slayd")
    reason = models.CharField(max_length=300, blank=True, verbose_name="izoh")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="vaqti")

    class Meta:
        ordering = ["-id"]
        verbose_name, verbose_name_plural = "limit yozuvi", "limit jurnali"
        constraints = [models.UniqueConstraint(fields=["order", "kind"], condition=Q(order__isnull=False), name="one_usage_of_a_kind")]

    def save(self, *args, **kwargs):
        if self.pk:
            raise TypeError("the usage journal is append-only")
        super().save(*args, **kwargs)


class SubscriptionLog(models.Model):
    subscription = models.ForeignKey(Subscription, models.CASCADE, related_name="log")
    from_status = models.CharField(max_length=16, verbose_name="oldingi holat")
    to_status = models.CharField(max_length=16, verbose_name="yangi holat")
    actor_type = models.CharField(max_length=8, choices=Actor, verbose_name="kim")
    actor_id = models.BigIntegerField(null=True, blank=True, verbose_name="ID")
    reason = models.CharField(max_length=300, blank=True, verbose_name="izoh")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="vaqti")

    class Meta:
        ordering = ["id"]


class Material(models.Model):
    """A file the student uploaded for a coursework. The file itself is deleted as soon as its text is read."""

    class State(models.TextChoices):
        PENDING = "pending"
        READY = "ready"
        FAILED = "failed"

    order = models.ForeignKey(Order, models.CASCADE, related_name="materials")
    name = models.CharField(max_length=120)
    key = models.CharField(max_length=200, blank=True)
    text = models.TextField(blank=True)
    status = models.CharField(max_length=8, choices=State, default=State.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["id"]


class Revision(models.Model):
    """The student asked to write some sections anew. The order runs again; if that fails, the old file stays."""

    class State(models.TextChoices):
        PENDING = "pending"
        DONE = "done"
        FAILED = "failed"

    order = models.ForeignKey(Order, models.CASCADE, related_name="revisions")
    run = models.PositiveSmallIntegerField()
    sections = models.JSONField()  # indexes of the sections in the plan
    comment = models.CharField(max_length=600)
    status = models.CharField(max_length=8, choices=State, default=State.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)
