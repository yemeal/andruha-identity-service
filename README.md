<div align="center">

# Andruha Identity Service

Учётные записи, аутентификация и сессии Andruha.

![Python](https://img.shields.io/badge/Python_3.14-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?logo=postgresql&logoColor=white)
![Apache Kafka](https://img.shields.io/badge/Apache_Kafka-231F20?logo=apachekafka&logoColor=white)

</div>

---

## Предметная область

- Ведёт регистрацию и состояние учётных записей. Завершает регистрацию после создания профиля в User Profile.
- Проверяет учётные данные, выдаёт access-токены, обновляет refresh-токены и отзывает сессии.
- Подтверждает наличие зарегистрированных активных учётных записей для других сервисов и публикует событие о завершённой регистрации.

## Локальная разработка

### В составе Andruha

Из корня Andruha с инициализированными субмодулями и Docker Compose v2 [подготовьте общий `.env` и ключи](https://github.com/yemeal/andruha-messenger/blob/main/docs/local-development.md). Затем запустите HTTP API и фоновые процессы Identity.

```powershell
docker compose up -d --build --wait identity-service identity-relay identity-registration-reconciler
docker compose ps identity-service identity-relay identity-registration-reconciler
```

HTTP API слушает порт `8001` в сети Compose. Публичный трафик проходит через API Gateway при запуске общего стенда.

### HTTP API на хосте

Нужны Python 3.14, `uv`, доступный с хоста PostgreSQL и локальные ключи из общей инструкции запуска. Из корня сервиса возьмите [`.env.example`](.env.example) за основу своего `.env` и задайте параметры хоста.

- Укажите адрес, порт и реквизиты PostgreSQL в `DATABASE_HOST`, `DATABASE_PORT`, `DATABASE_USER`, `DATABASE_PASSWORD` и `DATABASE_NAME`.
- Укажите локальные пути в `JWT_PRIVATE_KEY_PATH`, `JWT_PUBLIC_KEY_PATH` и `REPLAY_ENCRYPTION_KEY_PATHS` (формат `replay-v1=путь`).
- Для регистрации задайте доступный `PROFILE_SERVICE_URL` и `PROFILE_SERVICE_TOKEN`, совпадающий с `INTERNAL_API_TOKEN` User Profile. Для горячего кеша идемпотентности задайте адрес Valkey в `VALKEY_HOST` и `VALKEY_PORT`.

```powershell
uv sync --frozen
$env:PYTHONPATH = (Resolve-Path src).Path
uv run alembic upgrade head
uv run uvicorn --factory app.entrypoints.http.main:create_app --host 127.0.0.1 --port 8001 --reload
```

Проверьте `http://127.0.0.1:8001/health/ready` из другого терминала. Готовность HTTP зависит от PostgreSQL. Статус Valkey указан в ответе.

### Контейнер отдельно

Возьмите `.env.example` за основу для `.env`. Укажите адреса PostgreSQL и Valkey в сети `andruha-local` и пути к ключам внутри `/run/keys`. Переменная `ANDRUHA_KEYS_DIR` должна содержать абсолютный путь к локальному каталогу ключей. Выполните из каталога сервиса.

```powershell
docker buildx bake -f compose.build.yml --load --set identity-service.tags=andruha/identity-service:local identity-service
docker run --rm --network andruha-local --env-file .env -e RUN_MIGRATIONS=true --mount "type=bind,source=${env:ANDRUHA_KEYS_DIR},target=/run/keys,readonly" -p 127.0.0.1:8001:8001 andruha/identity-service:local
```

`RUN_MIGRATIONS=true` применяет миграции перед запуском HTTP. Используйте порт, заданный через `PORT`.

## Проверки

```powershell
uv run prek run --all-files
uv run pytest tests/unit -q
uv run pytest tests/integration -q
```

Интеграции используют выделенные PostgreSQL и Valkey из [руководства по тестам](tests/integration/README.md).

## Документация

- [Справочник Identity](docs/reference.md) — HTTP, восстановление регистрации, outbox и проверка фоновых процессов.
- [Документация Andruha](https://github.com/yemeal/andruha-messenger/tree/main/docs) — общий запуск, архитектура и межсервисные контракты.
