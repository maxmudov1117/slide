"""Compiles the panel's django.po to django.mo, so that the image does not need the gettext tools."""

import ast
import re
import struct
from pathlib import Path

FILE = Path(__file__).parents[1] / "apps/panel/locale/uz/LC_MESSAGES/django.po"
ENTRY = re.compile(r'^msgid (".*")\n(?:msgid_plural (".*")\n)?msgstr(?:\[0\])? (".*")$', re.M)


def build(text: str) -> bytes:
    pairs = sorted((("\0".join(ast.literal_eval(x) for x in (a, b) if x)).encode(), ast.literal_eval(c).encode()) for a, b, c in ENTRY.findall(text))
    n, keys, values, blob = len(pairs), [], [], b""
    start = 28 + 16 * n
    for k, _ in pairs:
        keys += [len(k), start + len(blob)]
        blob += k + b"\0"
    for _, v in pairs:
        values += [len(v), start + len(blob)]
        blob += v + b"\0"
    return struct.pack("<7I", 0x950412DE, 0, n, 28, 28 + 8 * n, 0, start) + struct.pack(f"<{4 * n}I", *keys, *values) + blob


if __name__ == "__main__":
    FILE.with_suffix(".mo").write_bytes(build(FILE.read_text()))
