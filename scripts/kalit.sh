#!/bin/bash
# Maxfiy kalitlarni .env ga yozadi. Yozayotganda ekranda ko'rinmaydi, chatga ham, logga ham tushmaydi.
# Enter bosilsa, eski qiymat joyida qoladi.
set -eu
cd "$(dirname "$0")/.."
FILE="${ENV_FILE:-.env}"
[ -f "$FILE" ] || { echo "$FILE topilmadi"; exit 1; }

put() { # put NOM qiymat
  local tmp line found=""
  tmp="$(mktemp "$FILE.XXXXXX")"; chmod 600 "$tmp"
  while IFS= read -r line || [ -n "$line" ]; do
    if [ "${line%%=*}" = "$1" ]; then printf '%s=%s\n' "$1" "$2"; found=1; else printf '%s\n' "$line"; fi
  done < "$FILE" > "$tmp"
  [ -n "$found" ] || printf '%s=%s\n' "$1" "$2" >> "$tmp"
  mv "$tmp" "$FILE"
}

ask() { # ask NOM "savol" qolip
  local value
  while :; do
    printf '%s\n(yozganingiz ko‘rinmaydi, o‘tkazib yuborish: Enter): ' "$2"
    IFS= read -rs value || value=""
    echo
    value="${value//[[:space:]]/}"
    [ -n "$value" ] || { echo "  o‘tkazildi"; echo; return 1; }
    if [[ "$value" =~ $3 ]]; then put "$1" "$value"; echo "  saqlandi"; echo; return 0; fi
    echo "  Bu kalitga o‘xshamaydi, to‘liq nusxalab qayta qo‘ying."
  done
}

TOKEN='^[0-9]{6,}:[A-Za-z0-9_-]{30,}$'
if ask GEMINI_API_KEY "1/3. Gemini kaliti" '^[A-Za-z0-9._-]{20,}$'; then put AI_PROVIDER gemini; fi
ask CUSTOMER_BOT_TOKEN "2/3. Mijozlar boti (@yopdimbot) tokeni" "$TOKEN" || true
ask ADMIN_BOT_TOKEN "3/3. Admin boti tokeni" "$TOKEN" || true

if [ "${ENV_FILE:-}" = "" ]; then
  echo "Dastur yangi kalitlar bilan qayta ishga tushmoqda..."
  docker compose up -d --wait >/dev/null 2>&1 || { echo "Ishga tushmadi: docker compose ps"; exit 1; }
  docker compose exec -T web python manage.py check_keys
fi
