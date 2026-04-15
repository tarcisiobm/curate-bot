#!/bin/bash
set -e

CRONTAB_FILE="/etc/cron.d/curatebot"

echo "Generating crontab from bot configs..."

python generate_crontab.py > "$CRONTAB_FILE"
echo "" >> "$CRONTAB_FILE"

chmod 0644 "$CRONTAB_FILE"
crontab "$CRONTAB_FILE"

mkdir -p /var/log/curatebot

echo "Scheduled bots:"
cat "$CRONTAB_FILE"

echo "Starting cron..."
exec cron -f
