#!/bin/sh
# Offline consistent volume backup / Согласованная копия остановленного тома
set -eu
cd "$(dirname "$0")/../.."
mkdir -p backups
chmod 700 backups
archive="hindsight-$(date -u +%Y%m%dT%H%M%SZ).tgz"
image='images.hindsight.ai/hindsight@sha256:173c2d5c0960995231f722bcb93ac66a73b22ddf3fd97ba797538e49b9f022c4'
docker compose -f infra/hindsight/compose.yaml stop hindsight
trap 'docker compose -f infra/hindsight/compose.yaml start hindsight' EXIT
# A stopped database volume is mounted read-only. / Остановленный том БД подключён только для чтения.
docker run --rm --user 0 --entrypoint /bin/sh \
  -v engineer-mind-memory_data:/source:ro \
  -v "$PWD/backups:/backup" "$image" \
  -c 'umask 077; tar czf "/backup/$1" -C /source .' sh "$archive"
printf '%s\n' "backups/$archive"
