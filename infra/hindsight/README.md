# Project memory / Проектная память

Bank / Банк: `engineer-mind`.
MCP URL: `http://127.0.0.1:8888/mcp/engineer-mind/`.

One bank initially; tags distinguish architecture, research, practices, experiments, troubleshooting, development, preferences and learning.
Один банк на старте; теги разделяют архитектуру, исследования, практики, эксперименты, ошибки, историю, предпочтения и обучение.
Tags are organization, not an authorization boundary. / Теги — организация, а не граница авторизации.

Use sync_retain for completed writes, or retain followed by get_operation until completion, for concise verified session summaries; recall at session start; reflect for synthesis when justified.
Для завершённой записи использовать sync_retain либо retain с ожиданием через get_operation; сохранять краткие проверенные итоги; recall — контекст в начале сессии; reflect — синтез при необходимости.
Include date, source path or URL, and status (verified, hypothesis, recommendation, approved).
Указывать дату, путь или URL источника и статус (проверено, гипотеза, рекомендация, утверждено).
Markdown and approved ADRs override generated memory. / Markdown и утверждённые ADR имеют приоритет.

## Agent integration / Интеграция агента

Project-scoped HTTP MCP is configured in `.codex/config.toml` with the URL above. A fresh `codex mcp list` process discovers it. No automatic transcript import or global hooks are installed.
Проектное HTTP MCP настроено в `.codex/config.toml`; новый процесс `codex mcp list` видит подключение. Автоимпорт истории и глобальные hooks не установлены.
The current official coding-agents package can install hooks plus MCP, but automatically ingests context and changes global agent settings.
Официальный пакет coding-agents умеет устанавливать hooks и MCP, но автоматически собирает контекст и меняет глобальные настройки.
Evaluate it separately after inspecting data scope and getting approval for automatic ingestion.
Рассмотреть отдельно после проверки границ данных и согласования автоматического сбора.

Only retain approved project summaries; never secrets, unrelated projects or raw private transcripts.
Сохранять только согласованные итоги проекта; не сохранять секреты, другие проекты или личные стенограммы.
No cloud fallback is allowed without consent. / Облачный fallback без согласия запрещён.

Default MCP has no authentication; published ports are restricted to loopback. Other local processes can still access it.
По умолчанию MCP без авторизации; порты ограничены loopback. Другие локальные процессы всё ещё могут обращаться к нему.
See ../../docs/development/BOOTSTRAP.md for lifecycle and acceptance checks.
