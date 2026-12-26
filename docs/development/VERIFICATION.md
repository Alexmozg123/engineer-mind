# Phase 0 verification / Проверки Phase 0

Date / Дата: 2026-12-26. These are bootstrap smoke checks, not a model-quality benchmark.
Это проверки запуска, а не бенчмарк качества модели.

| Check / Проверка | Result / Результат | Evidence / Доказательство |
|---|---|---|
| Compose configuration / Конфигурация | PASS | `docker compose -f infra/hindsight/compose.yaml config --quiet` |
| Native ARM64 image / Нативный образ | PASS | Registry manifest and container run / Манифест реестра и запуск |
| Local Ollama connection / Локальная Ollama | PASS | Startup log confirms `ollama/qwen2.5:3b` / Журнал подтверждает подключение |
| API health / Здоровье API | PASS | `/health`: healthy, database connected |
| UI | PASS | HTTP 200 after redirect / После перенаправления |
| Loopback binding / Привязка портов | PASS | Compose ps: 127.0.0.1:8888, 127.0.0.1:9999 |
| Retain | PASS | 1 synthetic item, 9.41 s, 3296 reported tokens / 1 синтетический факт |
| Recall | PASS | Retrieved cobalt workshop, 0.34 s / Получено cobalt workshop |
| Reflect | PASS | Correct answer with source facts, 13.45 s, 17156 reported tokens / Правильный ответ с источниками |
| Restart persistence / Сохранность после перезапуска | PASS | Same fact and observation returned / Вернулись тот же факт и observation |
| Russian query / Русский запрос | PASS | Same fact retrieved / Получен тот же факт |
| Fresh MCP client / Новый MCP-клиент | PASS | initialize, tools/list, tools/call recall |
| Fresh coding-agent session / Новая сессия агента | NOT PASSED / НЕ ПРОЙДЕНО | 4K/32K context rejected ~48K prompt; 64K test stopped for excessive local memory use / Контекст 4K/32K недостаточен; проверка 64K остановлена из-за нагрузки |
| Offline backup / Копия остановленного тома | PASS | `backups/hindsight-20261226T094810Z.tgz`, about 39 MiB, mode 0600 |
| Restore / Восстановление | PASS | Separate volume and API on 127.0.0.1:18888 returned same fact; temporary resources removed / Отдельный том вернул факт, временные ресурсы удалены |

## Reproduce / Повторить

From the project root / Из корня проекта:

```sh
python3 infra/hindsight/check_memory.py retain
python3 infra/hindsight/check_memory.py recall
python3 infra/hindsight/check_memory.py reflect
python3 infra/hindsight/check_mcp.py
infra/hindsight/backup.sh
python3 infra/hindsight/check_restore.py
```

Synthetic canary: test robot Aurora-742 stores its toolbox in the cobalt workshop.
Синтетический факт: тестовый робот Aurora-742 хранит инструменты в cobalt workshop.
Document ID: `phase0-canary-aurora-742`; tag: `bootstrap-canary`.
Raw results are ignored under `.runtime/`; backups are ignored under `backups/`.
Исходные результаты и резервные копии исключены из Git.

## Model provenance / Происхождение моделей

- Hindsight image digest: see Compose / Digest образа: см. Compose.
- Ollama `qwen2.5:3b`: `sha256:357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`.
- BAAI/bge-small-en-v1.5 cached revision / Ревизия кеша: `5c38ec7c405ec4b44b94cc5a9bb96e735b38267a`.
- hindsight-ai/hs-rerank-1 cached revision / Ревизия кеша: `6bc7caf42bfcd5873ed76309cd0785cb1f550f51`.

Image digest is pinned. Ollama/Hugging Face references remain mutable upstream; the observed revisions above document this installation. Review and revalidate before refreshing models.
Digest образа закреплён. Ссылки Ollama/Hugging Face изменяемы; выше зафиксированы наблюдаемые ревизии установки. Перед обновлением требуется повторная проверка.

## Limitations and lessons / Ограничения и уроки

- One synthetic fact does not prove reliability on real engineering material or general Russian retrieval quality. / Один факт не доказывает надёжность на реальном контексте или качество русского поиска.
- First reflect request used `include.facts=true` and received 422; release schema requires `{}`. The check was corrected and then passed. / Первый reflect получил 422 из-за include.facts=true; по схеме требуется {}, проверка исправлена и пройдена.
- The extractor classified the synthetic robot fact as experience; fact-type classification has not been evaluated. / Экстрактор классифицировал синтетический факт как experience; качество классификации не оценено.
- Observed Hindsight RSS via Docker stats: about 1.25 GiB after checks, excluding host Ollama and Docker VM overhead. / Около 1,25 ГиБ без Ollama хоста и накладных расходов VM.
- Token usage is reported by the provider, not a monetary invoice. No paid LLM API is configured. / Токены сообщает провайдер; это не счёт. Платная LLM API не настроена.
- API/MCP have no authentication; local processes can access loopback endpoints. / API/MCP без авторизации; локальные процессы имеют доступ.

## Fresh-session limitation / Ограничение новой сессии

A fresh Codex CLI process discovered the project MCP configuration. A separate MCP client successfully recalled the fact. These checks do not prove a complete coding-agent session can call memory.
Новый процесс Codex CLI обнаружил MCP-конфигурацию, отдельный MCP-клиент извлёк факт. Это не доказывает вызов памяти из полноценной сессии агента.
The local qwen3:4b harness needed about 48K prompt tokens. At 64K context, its temporary profile consumed about 12 GB; the integration attempt was interrupted to release host memory before a tool call completed.
Локальному harness qwen3:4b потребовалось около 48K токенов. При контексте 64K временный профиль занял около 12 ГБ; проверка остановлена до завершения вызова инструмента.
Project trust was saved through the CLI's standard --trust option to allow the project MCP configuration. No global memory hooks were installed.
Доверие к проекту сохранено штатным --trust для подключения проектного MCP. Глобальные hooks памяти не устанавливались.
The temporary Ollama alias is removed after testing; the original qwen3 and qwen2.5 models are preserved.
Временный alias Ollama удаляется после проверки; исходные qwen3 и qwen2.5 сохраняются.
Phase 0 remains open until fresh-session recall is demonstrated. Do not equate this first published iteration with completed installation acceptance.
Phase 0 остаётся открытой до демонстрации recall из новой сессии. Публикация первой итерации не означает завершения приёмки установки.

## Publication / Публикация

Bootstrap commit: `c22772cf24b600a6597b09c9bfa55ce4821ced25`.
Author and committer verified: `Alexmozg123 <alexwot1212@yandex.ru>`; local config only.
Автор и коммитер проверены; изменён только локальный конфиг проекта.
HTTPS push failed with invalid username/token; SSH authentication also failed. Remote main was rechecked and remained at `7304207f84efc059b61935537beef76c503ee12e`.
HTTPS push отклонён из-за авторизации; SSH также не авторизован. Проверенный удалённый main остался на исходном коммите.
No force push was attempted. / Force push не выполнялся.
