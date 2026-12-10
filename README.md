# FastAPI: ToDo and Short URL

Самостоятельный учебный проект с двумя независимыми FastAPI-сервисами. Данные каждого сервиса хранятся в отдельной SQLite-базе.

## Сервисы

### ToDo API

- `POST /items` — создать задачу;
- `GET /items` — получить список задач;
- `GET /items/{item_id}` — получить одну задачу;
- `PUT /items/{item_id}` — изменить задачу;
- `DELETE /items/{item_id}` — удалить задачу.

### Short URL API

- `POST /shorten` — создать короткую ссылку;
- `GET /{short_id}` — перейти по короткой ссылке;
- `GET /stats/{short_id}` — получить статистику ссылки.

У каждого сервиса доступна интерактивная документация FastAPI: `/docs`.

## Локальный запуск

ToDo API:

```powershell
cd todo_app
py -m pip install -r requirements.txt
py -m uvicorn main:app --reload --port 8000
```

Short URL API:

```powershell
cd shorturl_app
py -m pip install -r requirements.txt
py -m uvicorn main:app --reload --port 8001
```

После запуска откройте `http://localhost:8000/docs` или `http://localhost:8001/docs`.

## Docker

Из корня проекта соберите образы:

```powershell
docker build -t arteml052/todo-service:latest ./todo_app
docker build -t arteml052/shorturl-service:latest ./shorturl_app
```

Запустите контейнеры с именованными томами для SQLite:

```powershell
docker run -d --name artem-todo-app -p 8000:80 -v todo_data:/app/data arteml052/todo-service:latest
docker run -d --name artem-shorturl-app -p 8001:80 -v shorturl_data:/app/data arteml052/shorturl-service:latest
```

Тома `todo_data` и `shorturl_data` сохраняют базы данных при перезапуске контейнеров.
