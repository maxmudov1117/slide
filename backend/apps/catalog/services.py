from django.core.exceptions import ValidationError

from .models import MAX_PAGES, MAX_SLIDES, MIN_PAGES, MIN_SLIDES, PriceRule, PriceTier, Theme


def limits(code: str) -> tuple[int, int, str]:
    return (MIN_PAGES, MAX_PAGES, "bet") if code == PriceTier.WORK else (MIN_SLIDES, MAX_SLIDES, "slayd")


def check_ranges(ranges: list[tuple[int, int]], code: str = "simple") -> None:
    """Active ranges must cover 5-30 slides, or 10-40 pages, with no overlap and no hole."""
    want, last, what = limits(code)
    for lo, hi in sorted(ranges):
        if lo < want:
            raise ValidationError(f"{lo}–{hi} oralig‘i boshqasi bilan kesishadi")
        if lo > want:
            raise ValidationError(f"{want}–{lo - 1} {what} uchun narx yo‘q")
        want = hi + 1
    if want != last + 1:
        raise ValidationError(f"{want}–{last} {what} uchun narx yo‘q")


def price(slides: int, tier: str) -> int:
    """The only place where a price is computed. Whole so'm."""
    lo, hi, what = limits(tier)
    if not lo <= slides <= hi:
        raise ValidationError(f"{what}lar soni {lo} dan {hi} gacha")
    rule = PriceRule.objects.filter(tier_id=tier, is_active=True, min_slides__lte=slides, max_slides__gte=slides).get()
    return rule.amount * slides if rule.per_slide else rule.amount


def suited(subject: str) -> list[Theme]:
    """Active themes, those that match the subject first."""
    s = subject.lower().replace("'", "’").replace("‘", "’")
    themes = list(Theme.objects.filter(is_active=True))
    for t in themes:
        t.suits = bool(s) and any(x in s for x in t.subjects)
    return sorted(themes, key=lambda t: not t.suits)


def package(theme: Theme, version: int) -> str:
    """Folder of a theme version; an order keeps the version it was approved with."""
    return theme.package_key if version == 1 else f"{theme.package_key}_v{version}"
