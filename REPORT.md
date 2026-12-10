# Отчёт по итоговому заданию FastAPI

> Публикация и Docker-проверка выполнены 10.12.2026. Перед сдачей внесите только фамилию и учебную группу.

- ФИО: Артём `<фамилия и группа>`
- Дата проверки: 10.12.2026

## Ссылки

- GitHub: https://github.com/arteml052/fastapi-final-project
- Docker Hub — ToDo: https://hub.docker.com/r/arteml052/todo-service
- Docker Hub — Short URL: https://hub.docker.com/r/arteml052/shorturl-service

## Проверка

| Проверка | Результат |
| --- | --- |
| ToDo: `POST /items`, `GET /items`, `GET /items/{item_id}`, `PUT /items/{item_id}`, `DELETE /items/{item_id}` | 10.12.2026 — локальные автотесты выполнены. |
| Short URL: `POST /shorten`, `GET /{short_id}`, `GET /stats/{short_id}` | 10.12.2026 — локальные автотесты выполнены. |
| Сохранение данных после `docker compose restart` | 10.12.2026 — успешно: обе SQLite-записи сохранены после перезапуска контейнеров. |

Команда проверки сохранности данных: `powershell -ExecutionPolicy Bypass -File .\scripts\test_persistence.ps1`.
