#!/bin/bash
# Shu kompyuterdagi .env dan uchta maxfiy kalitni serverga ko'chiradi, ilovani qayta ishga tushiradi va botlarni ulaydi.
# Kalitlar faqat shifrlangan SSH orqali o'tadi, ekranda ko'rinmaydi.
set -eu
cd "$(dirname "$0")/.."
SERVER="${SERVER:-ubuntu@16.192.209.80}"
NAMES='GEMINI_API_KEY|CUSTOMER_BOT_TOKEN|ADMIN_BOT_TOKEN'
[ "$(grep -cE "^($NAMES)=.+" .env)" = 3 ] || { echo "Avval scripts/kalit.sh bilan uchala kalitni kiriting"; exit 1; }
grep -E "^($NAMES)=" .env | ssh "$SERVER" 'set -eu; cd ~/yopdim; umask 077; new="$(cat)"; grep -vE "^('"$NAMES"')=" .env > .env.new; printf "%s\n" "$new" >> .env.new; mv .env.new .env; echo "Kalitlar ko‘chirildi"'
ssh "$SERVER" 'cd ~/yopdim && docker compose --profile server up -d --wait >/dev/null 2>&1; docker compose exec -T web python manage.py check_keys && docker compose exec -T web python manage.py set_webhooks'
echo "Endi Telegram'da botingizga /start yozing."
