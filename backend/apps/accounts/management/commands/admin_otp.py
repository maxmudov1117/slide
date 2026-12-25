from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django_otp.plugins.otp_totp.models import TOTPDevice


class Command(BaseCommand):
    help = "Superadmin uchun ikki bosqichli kirishni yoqadi: chiqqan manzilni Google Authenticator kabi ilovaga kiriting."

    def add_arguments(self, parser):
        parser.add_argument("username")

    def handle(self, username, **_):
        user = get_user_model().objects.filter(username=username, is_superuser=True).first()
        if not user:
            raise CommandError("Bunday superadmin yo'q. Avval: python manage.py createsuperuser")
        TOTPDevice.objects.filter(user=user).delete()
        self.stdout.write(TOTPDevice.objects.create(user=user, name="telefon", confirmed=True).config_url)
