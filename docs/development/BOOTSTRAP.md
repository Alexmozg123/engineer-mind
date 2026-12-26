# Bootstrap / Подготовка проекта

## Scope and evidence / Объём и факты

Audit date / Дата аудита: 2026-12-26.
Apple M1 Pro ARM64, 16 GB RAM; macOS 27.2.1 (26B131).
Git 2.45.2; Homebrew 7.0.19; Docker 29.1.2; Compose 2.40.3; Python 3.14.10; Node 24.23.0; npm 11.21.3; Ollama 0.40.22.
Codex CLI 0.178.0-alpha.5; Claude Code 2.1.142. uv absent from PATH / uv отсутствует в PATH.
Initial free disk: about 38 GiB. Docker VM memory: about 7.65 GiB.
Изначально свободно около 38 ГиБ. Память Docker VM: около 7,65 ГиБ.

No application dependencies are installed. Host Python compatibility is not a reason to change it during this container-based bootstrap.
Зависимости приложения не установлены. Для контейнерной подготовки менять Python хоста не требуется.

## Operations / Управление

Run from the repository root / Выполнять из корня репозитория:

```sh
open -a Docker
docker compose -f infra/hindsight/compose.yaml config --quiet
docker compose -f infra/hindsight/compose.yaml up -d
docker compose -f infra/hindsight/compose.yaml ps
docker compose -f infra/hindsight/compose.yaml logs --tail 100
docker compose -f infra/hindsight/compose.yaml restart
# Stop without deleting persistent volumes / Остановить с сохранением томов
docker compose -f infra/hindsight/compose.yaml down
```

Never use `down -v` for normal shutdown: it deletes memory volumes.
Не применять `down -v` для обычной остановки: это удаляет тома памяти.

API: http://127.0.0.1:8888 ; UI: http://127.0.0.1:9999 .
Ollama remains on host loopback; Docker Desktop reaches it through host.docker.internal.
Ollama остаётся на loopback хоста; Docker Desktop обращается через host.docker.internal.
If connectivity fails, inspect it; do not expose Ollama to the LAN as a workaround.
Если связи нет, диагностировать её; не открывать Ollama в локальную сеть ради обхода.

## Versions and data / Версии и данные

Image: Hindsight 1.4.1 ARM64, pinned by manifest digest in Compose.
Образ: Hindsight 1.4.1 ARM64, digest манифеста закреплён в Compose.
LLM: installed `qwen2.5:3b`, observed ID `357c53fb659c`; 16384-token context.
LLM: установленная qwen2.5:3b, наблюдаемый ID 357c53fb659c; контекст 16384 токена.
Record model changes before use; model tags are mutable. / Фиксировать изменения моделей; теги изменяемы.
Data: `engineer-mind-memory_data`; cache: `engineer-mind-memory_models`.
Данные и кеш находятся в отдельных именованных томах.
No API keys or cloud LLM providers are configured. Model/image downloads require internet; memory inference is local.
API-ключи и облачные LLM не настроены. Загрузка образов/весов требует интернет; обработка памяти локальная.

## Backup and restore / Резервирование и восстановление

Stop the service before copying the PostgreSQL data directory. Back up the entire data volume, not individual files while running.
Перед копированием каталога PostgreSQL остановить сервис. Копировать весь том данных, не отдельные файлы во время работы.
Store backups under ignored `backups/` with restricted access. Backups contain project memory and must not enter Git.
Хранить копии в игнорируемом backups/ с ограниченным доступом. Они содержат память и не должны попадать в Git.
Restore into a new volume and test using the same pinned image before touching the original.
Восстанавливать в новый том и проверять тем же закреплённым образом, не меняя оригинал.
Run `infra/hindsight/backup.sh` to create a backup, then `python3 infra/hindsight/check_restore.py` to verify it in a temporary volume on port 18888. The restore check removes only its own temporary container and volume.
Для копии выполнить `infra/hindsight/backup.sh`, для проверки — `python3 infra/hindsight/check_restore.py`. Используются временный том и порт 18888; проверка удаляет только свои временные ресурсы.
Results / Результаты: [VERIFICATION.md](VERIFICATION.md).

## Phase 0 acceptance / Критерии Phase 0

- Retain a unique synthetic fact; wait for extraction to finish. / Сохранить уникальный синтетический факт и дождаться обработки.
- Recall the fact; inspect the returned content. / Извлечь факт и проверить содержимое.
- Reflect on it; inspect grounded synthesis. / Выполнить reflect и проверить опору на факт.
- Restart; recall the same fact. / Перезапустить и снова извлечь факт.
- Verify memory from a fresh coding-agent session. / Проверить память из новой сессии агента.
- Back up and restore into a separate volume; recall again. / Создать копию, восстановить в другой том и повторить recall.
- Record evidence and remaining limitations honestly. / Зафиксировать доказательства и ограничения.

## Sources / Источники

Checked 2026-12-26 / Проверено 2026-12-26:
- https://github.com/hindsightai/hindsight/releases/tag/v1.4.1
- https://hindsight.ai/oss/developer/installation
- https://hindsight.ai/oss/developer/models
- https://hindsight.ai/oss/developer/mcp-server
- https://hindsight.ai/oss/sdks/integrations/coding-agents
- https://raw.githubusercontent.com/hindsightai/hindsight/v1.4.1/.env.example

The release's .env.example was checked for the Ollama provider and context-window setting.
В .env.example релиза проверены провайдер Ollama и настройка окна контекста.
