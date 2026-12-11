#!/usr/bin/env sh
# Sauvegarde logique quotidienne de PostgreSQL (à lancer par cron), rétention 7 jours.
set -eu
DIR="$(dirname "$0")/../backups"; mkdir -p "$DIR"
FILE="$DIR/ambulink_$(date +%Y%m%d_%H%M).sql.gz"
docker compose exec -T db sh -c 'pg_dump -U "$POSTGRES_USER" "$POSTGRES_DB"' | gzip > "$FILE"
find "$DIR" -name 'ambulink_*.sql.gz' -mtime +7 -delete
echo "Sauvegarde : $FILE"
