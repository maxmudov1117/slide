"""Slide themes. The Mini App draws its previews from this same list."""

THEMES = [
    {"id": "klassik", "name": "Klassik", "premium": False, "bg": "FFFFFF", "text": "14213D", "muted": "5B6478",
     "accent": "0066D6", "soft": "EAF2FC", "font": "Arial", "deco": "bar"},
    {"id": "tun", "name": "Tun", "premium": False, "bg": "10141F", "text": "F5F7FA", "muted": "A9B2C3",
     "accent": "5AA9FF", "soft": "1D2434", "font": "Arial", "deco": "line"},
    {"id": "zarafshon", "name": "Zarafshon", "premium": False, "bg": "FBF7EF", "text": "2C2416", "muted": "75684F",
     "accent": "A8611A", "soft": "F2E8D5", "font": "Georgia", "deco": "frame"},
    {"id": "bahor", "name": "Bahor", "premium": False, "bg": "FFFFFF", "text": "12312B", "muted": "557069",
     "accent": "0B7A5E", "soft": "E5F4EF", "font": "Arial", "deco": "corner"},
    {"id": "sodda", "name": "Sodda", "premium": False, "bg": "FFFFFF", "text": "111111", "muted": "666666",
     "accent": "111111", "soft": "F2F2F2", "font": "Arial", "deco": "none"},
    {"id": "samarqand", "name": "Samarqand", "premium": True, "bg": "0E2F56", "text": "FFFFFF", "muted": "B9CBE2",
     "accent": "F0C05A", "soft": "184070", "font": "Georgia", "deco": "frame"},
    {"id": "anor", "name": "Anor", "premium": True, "bg": "FFF9F8", "text": "3A0F16", "muted": "7F5960",
     "accent": "B3203A", "soft": "FBE6E6", "font": "Arial", "deco": "bar"},
    {"id": "grafit", "name": "Grafit", "premium": True, "bg": "24262B", "text": "FFFFFF", "muted": "B8BCC6",
     "accent": "C6F24E", "soft": "33363D", "font": "Arial", "deco": "corner"},
]
BY_ID = {t["id"]: t for t in THEMES}
