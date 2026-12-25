from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.accounts.models import SiteSettings


class Command(BaseCommand):
    help = "Zaxira nusxa muvaffaqiyatli olinganini belgilaydi (scripts/backup.sh chaqiradi)."

    def handle(self, **_):
        SiteSettings.load()
        SiteSettings.objects.update(last_backup_at=timezone.now())
