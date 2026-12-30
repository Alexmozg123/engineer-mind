#!/bin/bash
# EN: Encrypts a verified snapshot for a public release; never packages OAuth or keys.
# RU: Шифрует проверенный снимок для публичного релиза, не включая OAuth и ключи.
set -euo pipefail
umask 077
cd "$(dirname "$0")/../.."
if [ "$#" -ne 2 ]; then
  echo 'Использование: infra/hindsight/seal_snapshot.sh ПАПКА_СНИМКА AGE_RECIPIENT' >&2
  exit 2
fi
python3 infra/hindsight/memory.py verify "$1"
age_command="${AGE_BIN:-age}"
command -v "$age_command" >/dev/null
mkdir -p backups/releases
name="project-memory-$(basename "$1").tar.age"
output="backups/releases/$name"
if [ -e "$output" ]; then
  echo 'Архив уже существует; перезапись запрещена' >&2
  exit 1
fi
trap 'rm -f "$output.partial"' EXIT
tar -cf - -C "$1" bank.zip manifest.json | "$age_command" -r "$2" -o "$output.partial"
mv "$output.partial" "$output"
(cd backups/releases && shasum -a 256 "$name" > "$name.sha256")
printf '%s\n' "$output" "$output.sha256"
