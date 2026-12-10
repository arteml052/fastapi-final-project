# Отчёт по итоговому заданию FastAPI

> Заполняется после фактической публикации. Не оставляйте значения в угловых скобках в сдаваемой версии.

- ФИО: Артём `<фамилия и группа>`
- Дата проверки: `<дд.мм.гггг>`

## Ссылки

- GitHub: `<https://github.com/ваш-логин/fastapi-final-project>`
- Docker Hub — ToDo: `<https://hub.docker.com/r/ваш-логин/todo-service>`
- Docker Hub — Short URL: `<https://hub.docker.com/r/ваш-логин/shorturl-service>`

## Проверка

| Проверка | Результат |
| --- | --- |
| ToDo: `POST /items`, `GET /items`, `GET /items/{item_id}`, `PUT /items/{item_id}`, `DELETE /items/{item_id}` | `<дата и результат>` |
| Short URL: `POST /shorten`, `GET /{short_id}`, `GET /stats/{short_id}` | `<дата и результат>` |
| Сохранение данных после `docker compose restart` | `<дата и результат>` |

Команда проверки сохранности данных: `powershell -ExecutionPolicy Bypass -File .\scripts\test_persistence.ps1`.
