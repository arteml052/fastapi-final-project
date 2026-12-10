# Итоговое задание FastAPI: ToDo и Short URL

Самостоятельный учебный проект с двумя независимыми FastAPI-сервисами. Оба хранят данные в SQLite; в Docker база находится в `/app/data` и переживает перезапуск контейнера благодаря именованному тому.

## Состав проекта

```
fastapi-final-project/
├── todo_app/          # CRUD API для задач
├── shorturl_app/      # сервис сокращения ссылок
├── scripts/           # проверка Docker и сохранности данных
├── docker-compose.yml
└── REPORT.md          # шаблон отчёта для сдачи
```

## Что реализовано

| Сервис | Эндпоинт | Назначение |
| --- | --- | --- |
| ToDo | `POST /items` | Создать задачу: `title`, необязательный `description`, `completed` |
| ToDo | `GET /items` | Получить все задачи |
| ToDo | `GET /items/{item_id}` | Получить задачу по ID |
| ToDo | `PUT /items/{item_id}` | Обновить один или несколько параметров задачи |
| ToDo | `DELETE /items/{item_id}` | Удалить задачу |
| Short URL | `POST /shorten` | Создать короткую ссылку из JSON `{"url":"https://..."}` |
| Short URL | `GET /{short_id}` | Перенаправить на исходный URL |
| Short URL | `GET /stats/{short_id}` | Получить URL, дату создания и число редиректов |

Также у каждого сервиса есть `GET /health` и интерактивная документация `/docs`.

## 1. Подготовка Windows

Установите Python 3.10+ и Docker Desktop, затем откройте PowerShell в папке проекта и проверьте:

```powershell
py --version
docker --version
docker compose version
```

Если команда `py` не найдена, во время установки Python включите опцию **Add Python to PATH**, закройте и заново откройте PowerShell. Перед Docker-проверками убедитесь, что Docker Desktop запущен.

## 2. Локальный запуск без Docker

Откройте два PowerShell-окна. В первом запустите ToDo:

```powershell
cd .\todo_app
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn main:app --reload --port 8000
```

Во втором аналогично запустите сервис коротких ссылок:

```powershell
cd .\shorturl_app
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn main:app --reload --port 8001
```

Документация будет доступна по адресам:

- http://127.0.0.1:8000/docs
- http://127.0.0.1:8001/docs

### Быстрая проверка через PowerShell

```powershell
$task = Invoke-RestMethod -Uri "http://127.0.0.1:8000/items" -Method Post -ContentType "application/json" -Body '{"title":"Сдать итоговое ДЗ","description":"FastAPI"}'
Invoke-RestMethod -Uri "http://127.0.0.1:8000/items/$($task.id)" -Method Get
Invoke-RestMethod -Uri "http://127.0.0.1:8000/items/$($task.id)" -Method Put -ContentType "application/json" -Body '{"completed":true}'

$link = Invoke-RestMethod -Uri "http://127.0.0.1:8001/shorten" -Method Post -ContentType "application/json" -Body '{"url":"https://example.com/very/long/address"}'
Invoke-RestMethod -Uri "http://127.0.0.1:8001/stats/$($link.short_id)" -Method Get
curl.exe -i $link.short_url
```

## 3. Автотесты без Docker

В каждом сервисе тест создаёт временную SQLite-базу, выполняет операции API и повторно открывает приложение, чтобы убедиться в сохранности данных.

```powershell
Push-Location .\todo_app
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q
Pop-Location

Push-Location .\shorturl_app
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q
Pop-Location
```

## 4. Запуск через Docker и именованные тома

Из корня проекта:

```powershell
docker compose up --build --detach
docker compose ps
```

Контейнеры откроются на `http://localhost:8000` и `http://localhost:8001`. Compose создаёт и подключает именованные тома `todo_data` и `shorturl_data`. Просмотреть их можно так:

```powershell
docker volume inspect todo_data
docker volume inspect shorturl_data
```

Для полной проверки данных до и после перезапуска:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\test_persistence.ps1
```

Остановить контейнеры, **не удаляя** данные:

```powershell
docker compose down
```

Не используйте `docker compose down --volumes`, если нужно сохранить базу: эта команда удалит именованные тома вместе с данными.

## 5. Сборка и проверка образов отдельными командами

Если сервисы были подняты через Compose, сначала выполните `docker compose down`, чтобы освободить порты 8000 и 8001.

```powershell
docker build -t todo-service:local .\todo_app
docker build -t shorturl-service:local .\shorturl_app
docker run --detach --name todo-api --publish 8000:80 --volume todo_data:/app/data todo-service:local
docker run --detach --name shorturl-api --publish 8001:80 --volume shorturl_data:/app/data shorturl-service:local
```

## 6. Публикация исходного кода на GitHub

1. На GitHub создайте пустой **public**-репозиторий, например `fastapi-final-project`. Не добавляйте README при создании: он уже есть в проекте.
2. В корне этого проекта выполните команды, подставив свой логин и имя репозитория:

```powershell
git init
git add .
git commit -m "Implement FastAPI final project"
git branch -M main
git remote add origin https://github.com/<ВАШ_ЛОГИН>/fastapi-final-project.git
git push -u origin main
```

3. Откройте репозиторий в браузере и скопируйте его адрес в `REPORT.md`.

## 7. Публикация образов на Docker Hub

1. Зарегистрируйтесь на Docker Hub (если аккаунта нет) и замените `<ВАШ_ЛОГИН_DOCKER_HUB>` на свой логин.
2. Войдите в Docker Hub. Пароль или токен вводите только в появившемся диалоге Docker — не сохраняйте его в проекте.
3. Соберите, пометьте и загрузите образы:

```powershell
docker login
docker build -t <ВАШ_ЛОГИН_DOCKER_HUB>/todo-service:latest .\todo_app
docker build -t <ВАШ_ЛОГИН_DOCKER_HUB>/shorturl-service:latest .\shorturl_app
docker push <ВАШ_ЛОГИН_DOCKER_HUB>/todo-service:latest
docker push <ВАШ_ЛОГИН_DOCKER_HUB>/shorturl-service:latest
```

4. Проверьте публикацию чистым запуском, затем внесите ссылки в `REPORT.md`:

```powershell
docker run --detach --publish 8000:80 --volume todo_data:/app/data <ВАШ_ЛОГИН_DOCKER_HUB>/todo-service:latest
docker run --detach --publish 8001:80 --volume shorturl_data:/app/data <ВАШ_ЛОГИН_DOCKER_HUB>/shorturl-service:latest
```

После заполнения отчёта добавьте его в уже созданный репозиторий:

```powershell
git add REPORT.md
git commit -m "Add submission links"
git push
```

## Перед сдачей

- [ ] Оба `/docs` открываются.
- [ ] Все перечисленные API-операции выполнены локально.
- [ ] `scripts/test_persistence.ps1` подтвердил сохранность данных после перезапуска.
- [ ] В публичном GitHub-репозитории есть два каталога сервисов, Dockerfile, requirements и README.
- [ ] Два образа доступны на Docker Hub.
- [ ] В `REPORT.md` стоят фактические ссылки, а не шаблонные значения.
