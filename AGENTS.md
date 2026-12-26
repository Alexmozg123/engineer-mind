# Working agreement / Рабочие правила

- Never use `codex` in Git branch names, including prefixes. / Не использовать `codex` в названиях Git-веток, включая префиксы.
- Stay in Phase 0 until the owner explicitly approves Phase 1. Do not implement the application or choose its stack yet. / Оставаться в Phase 0 до явного согласования Phase 1. Не реализовывать приложение и не утверждать его стек.
- Documentation: English and Russian. User communication: Russian. / Документация: английский и русский. Общение: русский.
- Prefer KISS, YAGNI, separation of concerns and evolutionary architecture. Explain significant choices and obtain approval. / Предпочитать простоту и эволюционную архитектуру; объяснять и согласовывать существенные решения.

- Git commits must use project-local `user.name=Alexmozg123` and `user.email=alexwot1212@yandex.ru`; verify before committing. / Коммиты должны использовать локальные имя и почту проекта; проверять перед коммитом.
- Remote / Репозиторий: https://github.com/Alexmozg123/engineer-mind . The owner authorized publishing the first bootstrap iteration; later publication follows explicit task scope. / Владелец разрешил публикацию первой итерации подготовки; дальнейшая публикация определяется явным заданием.

## Start a session / Начало сессии

1. Read this file, PROJECT_STATUS.md and relevant approved ADRs. / Прочитать этот файл, статус и утверждённые ADR.
2. Inspect Git status and existing changes before editing. / Проверить Git и изменения перед редактированием.
3. Recall relevant context from the `engineer-mind` Hindsight bank if available. If unavailable, report it and use Markdown. / Получить релевантную память; при недоступности сообщить и использовать Markdown.
4. Identify the current task and its phase gate. / Определить задачу и границу фазы.

## Memory / Память

Markdown and approved ADRs are authoritative; Hindsight supplements them.
Markdown и утверждённые ADR — источник истины; Hindsight их дополняет.
Use explicit retain, recall and reflect; do not automatically import transcripts or other projects.
Использовать явные retain, recall и reflect; не импортировать автоматически историю или другие проекты.
Store concise verified facts with dates, sources and status; label hypotheses and recommendations.
Сохранять краткие проверенные факты с датой, источником и статусом; помечать гипотезы и рекомендации.
Never store secrets. Never send project content to external LLMs without consent.
Не сохранять секреты. Не отправлять контекст внешним LLM без согласия.
Reflect output is a synthesis, not an approved decision. / Reflect — синтез, а не утверждённое решение.
See infra/hindsight/README.md for endpoint, tags and operations.

## End a session / Завершение сессии

Update PROJECT_STATUS.md and affected documentation; record checks, blockers, open questions and next action.
Обновить статус и документацию, зафиксировать проверки, блокеры, вопросы и следующий шаг.
Retain a concise approved session summary when memory is available; report failures honestly.
Сохранить краткий согласованный итог при доступной памяти; честно сообщить об ошибках.
Do not publish the repository without explicit approval. / Не публиковать репозиторий без явного согласия.
