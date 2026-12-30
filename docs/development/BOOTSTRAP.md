# Подготовка и обслуживание окружения

## Исходный аудит

Проверено 26 декабря 2026 года: Apple M1 Pro, ARM64, 16 ГБ RAM; macOS 27.2.1 (26B131). На старте свободно около 38 ГиБ диска, Docker VM выделено около 7,65 ГиБ RAM.

| Инструмент | Версия при установке |
|---|---|
| Git | 2.45.2 |
| Homebrew | 7.0.19 |
| Docker / Compose | 29.1.2 / 2.40.3 |
| Python | 3.14.10 |
| Node.js / npm | 24.23.0 / 11.21.3 |
| Ollama | 0.40.22 |
| Codex CLI | 0.178.0-alpha.5 |
| Claude Code | 2.1.142 |

`uv` не найден в PATH. Зависимости приложения не устанавливались. Для запуска Hindsight в контейнере менять Python хоста не требуется.

## Запуск и остановка

Выполнять из корня репозитория:

```sh
open -a Docker
docker compose -f infra/hindsight/compose.yaml config --quiet
docker compose -f infra/hindsight/compose.yaml up -d
docker compose -f infra/hindsight/compose.yaml ps
docker compose -f infra/hindsight/compose.yaml logs --tail 100
```

Перезапуск:

```sh
docker compose -f infra/hindsight/compose.yaml restart
```

Остановка с сохранением томов:

```sh
docker compose -f infra/hindsight/compose.yaml down
```

Не применять `down -v` для обычной остановки: эта команда удаляет постоянные тома памяти.

API: http://127.0.0.1:8888 . Интерфейс: http://127.0.0.1:9999 .

Для LLM-обработки используется подписка ChatGPT через OpenAI. Ollama основному сервису больше не требуется. Вход и повторная авторизация описаны в [инструкции](../../infra/hindsight/CHATGPT_SETUP.md).

## Версии и хранение

Hindsight 1.4.1 ARM64 закреплён digest образа в `infra/hindsight/compose.yaml`. Используется провайдер `chatgpt` с моделью `gpt-6-luna`. LLM-запросы ограничены одним одновременным вызовом и тайм-аутом 300 секунд.

- Данные PostgreSQL: том `engineer-mind-memory_data`, каталог контейнера `/home/hindsight/.pg0`.
- Кеш моделей: том `engineer-mind-memory_models`, каталог `/home/hindsight/.cache`.

API-ключ не используется. База и поиск остаются локальными, LLM-обработка выполняется OpenAI с разрешения владельца и расходует лимиты подписки. OAuth хранится в отдельном томе `engineer-mind-memory_chatgpt-auth`, не входящем в резервную копию базы. При потере авторизации нужен повторный вход. Наблюдаемые ревизии моделей записаны в [результатах проверок](VERIFICATION.md).

## Резервное копирование

Для переезда и версионных снимков использовать [переносимый экспорт](../../infra/hindsight/PORTABILITY.md): `python3 infra/hindsight/memory.py export`. Для внешнего хранения предусмотрены зашифрованные вложения Releases рядом со сборками. Команды ниже создают физическую копию тома для отката в совместимой среде.

```sh
infra/hindsight/backup.sh
```

Скрипт останавливает сервис, копирует весь том БД в архив и запускает сервис обратно. Копии находятся в `backups/`, исключены из Git и создаются с доступом только владельцу. Они содержат проектную память.

Проверка восстановления:

```sh
python3 infra/hindsight/check_restore.py
```

Скрипт восстанавливает последнюю копию в отдельный временный том, запускает проверочный API на `127.0.0.1:18888` и извлекает тестовый факт. Основной том не меняется. При завершении удаляются только временные ресурсы этой проверки.

## Критерии приёмки фазы 0

1. Документация, инструкции агентам и Git готовы.
2. Hindsight использует постоянное хранилище, закреплённый образ и локальные порты.
3. Проверены `retain`, `recall` и `reflect` на тестовом факте.
4. После перезапуска факт доступен.
5. Новая сессия агента получает факт через MCP.
6. Резервная копия восстановлена в отдельное хранилище и проверена.
7. Ограничения, результаты и следующий шаг отражены в документации и памяти.

## Источники установки

Изучены 26 декабря 2026 года; новые версии автоматически не устанавливаются:

- [Релиз Hindsight 1.4.1](https://github.com/hindsightai/hindsight/releases/tag/v1.4.1).
- [Официальная установка](https://hindsight.ai/oss/developer/installation).
- [Настройка моделей](https://hindsight.ai/oss/developer/models).
- [MCP-сервер](https://hindsight.ai/oss/developer/mcp-server).
- [Интеграция coding-агентов](https://hindsight.ai/oss/sdks/integrations/coding-agents).
- [Пример окружения закреплённого релиза](https://raw.githubusercontent.com/hindsightai/hindsight/v1.4.1/.env.example).
