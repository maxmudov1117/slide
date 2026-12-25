#!/bin/sh
# Daily database backup; keep 14 days. cron: 30 3 * * * /path/to/scripts/backup.sh
set -e
cd "$(dirname "$0")/.."
dir="${BACKUP_DIR:-backups}"
remote="${BACKUP_REMOTE:-$(sed -n 's/^BACKUP_REMOTE=//p' .env)}"
umask 077
mkdir -p "$dir"
file="$dir/yopdim-$(date +%Y%m%d-%H%M%S).dump"
docker compose exec -T postgres sh -c 'pg_dump -Fc -U "$POSTGRES_USER" "$POSTGRES_DB"' > "$file.part"
docker compose exec -T postgres pg_restore --list < "$file.part" > /dev/null # readable, not cut short
mv "$file.part" "$file"
find "$dir" -name 'yopdim-*.dump' -mtime +14 -delete
if [ -z "$remote" ]; then
  echo "$file (faqat shu kompyuterda: BACKUP_REMOTE yozilmagan, shuning uchun ogohlantirish o'chmaydi)" >&2
  exit 0
fi
rsync -a --delete --include 'yopdim-*.dump' --exclude '*' "$dir/" "$remote/"
docker compose exec -T web python manage.py backup_done
echo "$file -> $remote"
