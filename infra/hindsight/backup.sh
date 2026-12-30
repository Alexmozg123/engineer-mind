#!/bin/sh
# EN: Creates a consistent backup while the database volume is stopped.
# RU: Создаёт согласованную копию тома при остановленной базе данных.
set -eu
cd "$(dirname "$0")/../.."
mkdir -p backups
chmod 700 backups
archive="hindsight-$(date -u +%Y%m%dT%H%M%SZ).tgz"
image='images.hindsight.ai/hindsight@sha256:173c2d5c0960995231f722bcb93ac66a73b22ddf3fd97ba797538e49b9f022c4'
docker compose -f infra/hindsight/compose.yaml stop hindsight
trap 'docker compose -f infra/hindsight/compose.yaml start hindsight' EXIT
# EN: Mount the stopped database volume read-only to preserve its contents.
# RU: Подключаем остановленный том БД только для чтения, сохраняя его содержимое.
docker run --rm --user 0 --entrypoint /bin/sh \
  -v engineer-mind-memory_data:/source:ro \
  -v "$PWD/backups:/backup" "$image" \
  -c 'umask 077; tar czf "/backup/$1" -C /source .' sh "$archive"
printf '%s\n' "backups/$archive"
