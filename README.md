# Yopdim

Talaba Telegram Mini App’da slayd buyurtma qiladi, admin chatida to‘laydi va tayyor faylni botdan oladi. Talab: [docs/TZ-MVP.md](docs/TZ-MVP.md), nima tekshirilgani: [docs/HOLAT.md](docs/HOLAT.md).

| Papka | Nima |
|---|---|
| `backend/` | Django API, admin bot, mijoz boti, navbat, PPTX yasovchi |
| `miniapp/` | Telegram ichida ochiladigan ilova |
| `scripts/` | tekshiruv, zaxira nusxa, tiklash sinovi |
| `archive/` | hozircha chetga olingan ishlar (obuna ekranlari, eski GitHub kodi) |

## Kompyuterda ishga tushirish

Docker va Node kerak. `.env.example` nusxasini `.env` deb saqlang, `DJANGO_SECRET_KEY`, `POSTGRES_PASSWORD`, `WEBHOOK_SECRET` ga uzun tasodifiy matn yozing.

```bash
docker compose up -d --build
```

```bash
npm --prefix miniapp install && npm --prefix miniapp run dev
```

Ilova: http://localhost:5190. `TEST_MODE=true` bo‘lsa, Telegram’siz kiriladi, reja va matn namuna bo‘ladi, “To‘lovni tasdiqlash” tugmasi ilovaning o‘zida turadi.

Telegram botlarini shu kompyuterda sinash uchun `.env` ga ikkala tokenni yozing:

```bash
docker compose --profile polling up -d
```

## Sozlash

1. `docker compose exec web python manage.py createsuperuser`
2. `docker compose exec web python manage.py admin_otp <login>`: chiqqan manzil telefondagi kod ilovasiga kiritiladi (serverda ikki bosqichli kirish majburiy).
3. Boshqaruv `/boshqaruv/` da: **Sozlamalar** (admin username’i, ish vaqti, operatorlar guruhi, superadmin chati, kunlik AI chegarasi), **Operatorlar** (Telegram ID), **Narxlar**, **Theme’lar** (qaysi biri premium).

## Serverga chiqarish

`.env` da: `TEST_MODE=false`, `AI_PROVIDER=gemini`, `GEMINI_API_KEY`, ikkala bot tokeni, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`, `PUBLIC_URL`, `MINIAPP_URL`, `BACKUP_REMOTE`. HTTPS’ni serverdagi nginx yoki Caddy qiladi va `127.0.0.1:8080` ga uzatadi (bunda `NUM_PROXIES=2`).

```bash
scripts/check.sh
```

```bash
docker compose --profile server up -d --build
```

```bash
docker compose exec web python manage.py set_webhooks
```

Zaxira nusxa cron’ga qo‘yiladi: `30 3 * * * /yo‘l/scripts/backup.sh`. Tiklashni sinash: `scripts/restore-check.sh`.

Ko‘rsatkichlar (konversiya, tasdiqlash vaqti, qaytarish, bitta fayl tannarxi): `docker compose exec web python manage.py report`.
