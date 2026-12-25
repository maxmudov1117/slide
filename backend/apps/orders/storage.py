"""Files live in Django's default storage: a disk volume now, S3 later by changing one setting."""

import hashlib
from datetime import timedelta

from django.core import signing
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
from django.utils import timezone

from .models import GeneratedFile, GenerationJob, Order

KEEP = timedelta(days=30)
LINK_AGE = 600
PREVIEW_AGE = 3600
SALT = "file-link"
PREVIEW_SALT = "preview-link"


def put(key: str, data: bytes) -> str:
    if default_storage.exists(key):
        default_storage.delete(key)
    return default_storage.save(key, ContentFile(data))


def save_result(order: Order, data: bytes, fmt: str = "") -> GeneratedFile:
    fmt = fmt or order.output_format
    key = put(f"orders/{order.public_id}/{order.run}.{fmt}", data)
    return GeneratedFile.objects.create(order=order, run=order.run, format=fmt, storage_key=key, size=len(data),
                                        sha256=hashlib.sha256(data).hexdigest(), expires_at=timezone.now() + KEEP)


def _picture(public_id, n: int) -> str:
    return f"previews/{public_id}/{n}.webp"


def save_preview(order: Order, pictures: list[bytes]) -> None:
    drop_preview(order)
    for n, data in enumerate(pictures, 1):
        put(_picture(order.public_id, n), data)
    order.preview_pages = len(pictures)


def drop_preview(order: Order) -> None:
    for n in range(1, order.preview_pages + 1):
        default_storage.delete(_picture(order.public_id, n))
    order.preview_pages = 0


def preview_links(order: Order) -> list[str]:
    return [signing.dumps([str(order.public_id), n], salt=PREVIEW_SALT, compress=False) for n in range(1, order.preview_pages + 1)]


def picture(token: str) -> bytes | None:
    try:
        public_id, n = signing.loads(token, salt=PREVIEW_SALT, max_age=PREVIEW_AGE)
        with default_storage.open(_picture(public_id, n)) as f:
            return f.read()
    except (signing.BadSignature, FileNotFoundError):
        return None


def current_file(order: Order, fmt: str = "") -> GeneratedFile | None:
    return order.files.filter(expires_at__gt=timezone.now(), format=fmt or order.output_format).order_by("-run").first()


def read(file: GeneratedFile) -> bytes:
    with default_storage.open(file.storage_key) as f:
        return f.read()


def link(file: GeneratedFile) -> str:
    return signing.dumps(file.pk, salt=SALT, compress=False)


def from_link(token: str) -> GeneratedFile | None:
    try:
        return GeneratedFile.objects.select_related("order").filter(pk=signing.loads(token, salt=SALT, max_age=LINK_AGE), expires_at__gt=timezone.now()).first()
    except signing.BadSignature:
        return None


def filename(order: Order, fmt: str) -> str:
    safe = "".join(c if c.isalnum() or c in " -_‘’" else " " for c in order.topic)
    return f"{' '.join(safe.split())[:60].strip() or ('Kurs ishi' if order.is_work else 'Taqdimot')} ({order.code}).{fmt}"


def remove_files(order: Order) -> None:
    for m in order.materials.exclude(key=""):
        default_storage.delete(m.key)
    order.materials.all().delete()
    drop_preview(order)
    Order.objects.filter(pk=order.pk).update(preview_pages=0)
    for f in order.files.all():
        default_storage.delete(f.storage_key)
        f.delete()
    for job in GenerationJob.objects.filter(order=order).exclude(pptx_key=""):
        default_storage.delete(job.pptx_key)
        GenerationJob.objects.filter(pk=job.pk).update(pptx_key="")
