# Переход на подписку ChatGPT

30 декабря 2026 года владелец разрешил использовать подписку ChatGPT для обработки памяти через OpenAI. База PostgreSQL, embeddings и reranker остаются локальными. Запросы обработки памяти отправляются OpenAI и расходуют лимиты подписки; отдельный API-ключ не используется.

## Текущее состояние

Установленный образ Hindsight 1.4.1 поддерживает `hindsight-admin chatgpt login`. Обновление образа не требуется. Перед изменением создана копия `backups/hindsight-20261230T103848Z.tgz`.

В Compose подготовлен провайдер `chatgpt` и отдельный том `engineer-mind-memory_chatgpt-auth` для OAuth. Каталог имеет владельца UID 1000 и права 0700. Этот том не содержит базу памяти и не использует учётные данные Codex. Токены в Git и чат не сохраняются.

Авторизация завершена владельцем. Основной сервис переключён на `chatgpt / gpt-6-luna`, право использования подписки подтверждено. Старый факт доступен в прежнем томе памяти. Новая запись, поиск и reflect через подписку проверены. Результаты и проверка пересоздания контейнера записаны в [отчёте](../../docs/development/VERIFICATION.md).

## Вход через браузер

Из корня проекта:

```sh
docker compose -f infra/hindsight/compose.yaml run --rm --no-deps --name engineer-mind-chatgpt-login -p 127.0.0.1:1455:1456 -v "$PWD/infra/hindsight/login_chatgpt.py:/login_chatgpt.py:ro" --entrypoint python hindsight -u /login_chatgpt.py
```

Открыть выданный официальный URL OpenAI и подтвердить использование плана для Hindsight. Вспомогательный скрипт не меняет OAuth: он передаёт callback с опубликованного порта в loopback-слушатель официальной команды внутри контейнера, не записывая содержимое callback. Порт хоста доступен только на 127.0.0.1; после входа одноразовый контейнер удаляется.

Том OAuth должен оставаться доступным для записи: токены обновляются и ротируются. Резервные копии памяти не включают этот том; при его утрате потребуется повторный вход. Не копировать токены вручную в документацию и не подключать auth.json Codex.

## После входа

Проверить статус без вывода токенов, затем применить Compose:

```sh
docker compose -f infra/hindsight/compose.yaml run --rm --no-deps --entrypoint hindsight-admin hindsight chatgpt status
docker compose -f infra/hindsight/compose.yaml up -d
```

Проверить старый факт, новую запись, поиск и reflect; перезапустить сервис и повторить поиск. Не считать переход завершённым по одному успешному `/health`.

Источник: https://hindsight.ai/oss/developer/models#chatgpt-setup-sign-in-with-chatgpt
