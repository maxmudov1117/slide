from datetime import time

from django.core.exceptions import ValidationError
from django.db import models


class Language(models.TextChoices):
    UZ = "uz", "O‘zbek (lotin)"
    UZ_CYRL = "uz-Cyrl", "O‘zbek (kirill)"
    RU = "ru", "Rus"


class Customer(models.Model):
    """The Telegram user from TZ 9 ("User"). Django's own users are only for the superadmin."""

    telegram_id = models.BigIntegerField(unique=True, null=True, blank=True, verbose_name="Telegram ID")  # empty after the customer deletes their data
    username = models.CharField(max_length=64, blank=True, verbose_name="username")
    first_name = models.CharField(max_length=128, blank=True, verbose_name="ism")
    language = models.CharField(max_length=8, choices=Language, default=Language.UZ, verbose_name="til")
    can_write = models.BooleanField(default=False, verbose_name="bot yoza oladi")
    is_blocked = models.BooleanField("bloklangan", default=False)
    balance = models.PositiveIntegerField("balans, so‘m", default=0)  # changes only in apps/orders/balance.py; the database refuses a value below zero
    usage_reminders = models.BooleanField("obuna eslatmalari", default=True)
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="kelgan vaqti")

    is_authenticated = True  # DRF only asks this of request.user

    @property
    def chat_id(self) -> int | None:
        """Where the bot may write; nowhere for test and deleted accounts."""
        return self.telegram_id if self.telegram_id and self.telegram_id > 0 else None

    class Meta:
        verbose_name, verbose_name_plural = "mijoz", "mijozlar"

    def __str__(self):
        return f"{self.first_name} (@{self.username})" if self.username else self.first_name or f"Mijoz {self.pk}"


class Profile(models.Model):
    user = models.OneToOneField(Customer, models.CASCADE, related_name="profile")
    full_name = models.CharField(max_length=80, blank=True)
    university = models.CharField(max_length=120, blank=True)
    group = models.CharField(max_length=20, blank=True)

    class Meta:
        verbose_name, verbose_name_plural = "profil", "profillar"


class Operator(models.Model):
    telegram_id = models.BigIntegerField(unique=True, verbose_name="Telegram ID")
    name = models.CharField("ism", max_length=80)
    is_active = models.BooleanField("faol", default=True)

    class Meta:
        verbose_name, verbose_name_plural = "operator", "operatorlar"

    def __str__(self):
        return self.name


class SiteSettings(models.Model):
    """One row, edited in Django admin."""

    admin_username = models.CharField("to‘lov qabul qiladigan admin username’i", max_length=64, blank=True, help_text="@ belgisisiz")
    work_start = models.TimeField("ish boshlanishi", default=time(8))
    work_end = models.TimeField("ish tugashi", default=time(23))
    operator_chat_id = models.BigIntegerField("operatorlar guruhi", null=True, blank=True, help_text="Bo‘sh bo‘lsa, karta har operatorga shaxsan boradi")
    alert_chat_id = models.BigIntegerField("superadmin chati", null=True, blank=True)
    daily_ai_limit_usd = models.DecimalField("kunlik AI chegarasi, $", max_digits=8, decimal_places=2, default=5)
    usd_rate = models.PositiveIntegerField("dollar kursi, so‘m", null=True, blank=True, help_text="AI xarajatini so‘mga o‘girish uchun. Bo‘sh bo‘lsa, xarajat faqat dollarda ko‘rinadi")
    review_works = models.PositiveSmallIntegerField("operator ko‘radigan birinchi kurs ishlari", default=50, help_text="Shuncha ish yuborishdan oldin operator tasdig‘ini kutadi. 0 bo‘lsa, darrov yuboriladi")
    subscriptions_enabled = models.BooleanField("obuna sotuvda", default=False, help_text="O‘chirilsa, yangi obuna sotilmaydi, olinganlari ishlayveradi")
    last_backup_at = models.DateTimeField("oxirgi zaxira nusxa", null=True, blank=True, editable=False)

    class Meta:
        verbose_name = verbose_name_plural = "sozlamalar"

    def __str__(self):
        return "Sozlamalar"

    def clean(self):
        self.admin_username = self.admin_username.strip().lstrip("@")
        if self.work_start == self.work_end:
            raise ValidationError("Ish vaqti bo‘sh bo‘lmasin")

    @classmethod
    def load(cls) -> "SiteSettings":
        return cls.objects.get_or_create(pk=1)[0]
