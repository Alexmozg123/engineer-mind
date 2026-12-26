# ADR 0001: Local development memory / Локальная память разработки

## Status / Статус
Accepted 2026-12-26 for Phase 0 development tooling only.
Принято 2026-12-26 только для инструментов разработки Phase 0.

## Context / Контекст
The owner needs continuity between engineering sessions, with Markdown as the source of truth and no unapproved external processing.
Нужна преемственность сессий; Markdown остаётся источником истины, внешняя обработка требует согласия.
The host has an M1 Pro, 16 GB RAM and existing Docker/Ollama installations.
На хосте M1 Pro, 16 ГБ RAM и установленные Docker/Ollama.

## Decision / Решение
Use local Hindsight in Docker Compose with persistent storage and host Ollama; bind exposed ports to loopback.
Использовать локальный Hindsight в Compose с постоянным хранилищем и Ollama хоста; открытые порты привязать к loopback.
Use one project memory bank, explicit writes and source/status annotations; retain no secrets.
Использовать один банк проекта, явное сохранение с источником и статусом; не сохранять секреты.
Start with the existing small local model and validate empirically before accepting readiness.
Начать с установленной небольшой модели; готовность подтвердить практическими проверками.

## Alternatives / Альтернативы
- Markdown only: simpler, but semantic cross-session retrieval is manual. / Только Markdown: проще, но поиск контекста ручной.
- Cloud LLM memory: potentially stronger models, but external processing and variable cost. / Облачная LLM: потенциально сильнее, но внешняя обработка и переменная стоимость.
- Native Python deployment: less container overhead, more host dependency coupling. / Нативный Python: меньше накладных расходов контейнера, больше зависимостей хоста.
- Separate PostgreSQL service: easier independent database management, more configuration. / Отдельная PostgreSQL: независимое управление, больше конфигурации.

## Trade-offs / Компромиссы
Local processing avoids cloud inference charges but uses limited host RAM and may reduce extraction quality and speed.
Локальная обработка исключает расходы на облачный инференс, но расходует RAM и может снижать качество и скорость.
Embedded database simplifies bootstrap; backup requires coordinated shutdown or a database-aware procedure.
Встроенная БД упрощает старт; резервирование требует согласованной остановки или средств БД.
English default embeddings may retrieve Russian text less effectively; bilingual retrieval needs explicit evaluation.
Англоязычные embeddings по умолчанию могут хуже искать русский текст; нужен отдельный двуязычный тест.

## Consequences / Последствия
Validate retain, recall, reflect, restart persistence and fresh-session access. Document failures; do not silently switch to cloud.
Проверить retain, recall, reflect, сохранность после перезапуска и новую сессию. Фиксировать ошибки; не переходить молча на облако.
This does not select memory technology for the future product. / Это не выбор технологии памяти будущего продукта.
