from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

MIN_SLIDES, MAX_SLIDES = 5, 30
MIN_PAGES, MAX_PAGES = 10, 80


class Tier(models.TextChoices):
    SIMPLE = "simple", "Oddiy"
    PREMIUM = "premium", "Premium"


class Theme(models.Model):
    code = models.SlugField(unique=True)
    family = models.CharField("oila", max_length=20)
    name = models.CharField("nomi", max_length=40)
    tier = models.CharField("turi", max_length=8, choices=Tier, default=Tier.SIMPLE)
    version = models.PositiveSmallIntegerField("versiya", default=1)
    package_key = models.CharField("paket papkasi", max_length=60)
    subjects = models.JSONField("mos fanlar", default=list, help_text="Fan nomining boshi yoki bo‘lagi, kichik harfda")
    is_active = models.BooleanField("faol", default=True)
    sort = models.PositiveSmallIntegerField("tartib", default=0)

    class Meta:
        ordering = ["sort", "code"]
        verbose_name, verbose_name_plural = "dizayn", "dizaynlar"

    def __str__(self):
        return self.name


class PriceTier(models.Model):
    """Groups the price rules of one theme type so that the whole range is checked together."""

    WORK = "work"  # coursework, priced by the page
    code = models.CharField("nima uchun", max_length=8, choices=[*Tier.choices, (WORK, "Kurs ishi, bet bo‘yicha")], primary_key=True)

    class Meta:
        verbose_name, verbose_name_plural = "narx jadvali", "narxlar"

    def __str__(self):
        return self.get_code_display()


class PriceRule(models.Model):
    tier = models.ForeignKey(PriceTier, models.CASCADE, related_name="rules")
    min_slides = models.PositiveSmallIntegerField("dan", validators=[MinValueValidator(MIN_SLIDES), MaxValueValidator(MAX_PAGES)])
    max_slides = models.PositiveSmallIntegerField("gacha", validators=[MinValueValidator(MIN_SLIDES), MaxValueValidator(MAX_PAGES)])
    amount = models.PositiveIntegerField("summa, so‘m")
    per_slide = models.BooleanField("har slayd yoki bet uchun", default=False, help_text="Belgilansa, summa slaydlar yoki betlar soniga ko‘paytiriladi")
    is_active = models.BooleanField("faol", default=True)

    class Meta:
        ordering = ["min_slides"]
        verbose_name, verbose_name_plural = "narx qoidasi", "narx qoidalari"
        constraints = [models.CheckConstraint(condition=models.Q(max_slides__gte=models.F("min_slides")), name="price_range_order")]
