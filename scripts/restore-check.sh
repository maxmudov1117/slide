#!/bin/sh
# Restores the newest backup into a separate temporary database and compares it with the live one. The live one is only read.
set -e
cd "$(dirname "$0")/.."
file="${1:-$(ls -t "${BACKUP_DIR:-backups}"/yopdim-*.dump | head -1)}"
pg() { docker compose exec -T postgres sh -c "$1"; }
pg 'dropdb --if-exists -U "$POSTGRES_USER" yopdim_restore_check && createdb -U "$POSTGRES_USER" yopdim_restore_check'
pg 'pg_restore --exit-on-error -U "$POSTGRES_USER" -d yopdim_restore_check' < "$file"
q="select (select count(*) from orders_order)||' buyurtma, '||(select count(*) from orders_payment)||' to''lov, '||(select count(*) from accounts_customer)||' mijoz'"
echo "Nusxada:  $(pg "psql -At -U \"\$POSTGRES_USER\" -d yopdim_restore_check -c \"$q\"")"
echo "Bazada:   $(pg "psql -At -U \"\$POSTGRES_USER\" -d \"\$POSTGRES_DB\" -c \"$q\"")"
pg 'dropdb -U "$POSTGRES_USER" yopdim_restore_check'
