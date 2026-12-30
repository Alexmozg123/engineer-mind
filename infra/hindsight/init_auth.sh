#!/bin/sh
# EN: Initializes OAuth volume permissions for the image's non-root user.
# RU: Настраивает права OAuth-тома для непривилегированного пользователя образа.
set -eu
cd "$(dirname "$0")/../.."
docker compose -f infra/hindsight/compose.yaml run --rm --no-deps --user 0 --entrypoint /bin/sh hindsight -c 'chown 1000:1000 /home/hindsight/.hindsight/chatgpt && chmod 700 /home/hindsight/.hindsight/chatgpt'
