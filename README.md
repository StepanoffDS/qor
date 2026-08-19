# Music Catalog

Веб-приложение для каталога музыки. Пользователь может управлять исполнителями, альбомами, песнями и треками внутри альбомов.

Проект состоит из двух частей:

- `backend/` — Django + Django REST Framework, SQLite и OpenAPI;
- `frontend/` — Vue 3 + Vite + Quasar + TypeScript.

Авторизация, загрузка обложек и проигрывание музыки в проект не входят.

## Быстрый запуск через Docker

Это рекомендуемый способ запуска: Python и Node.js локально не нужны.

### Что установить

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) для macOS и Windows;
- Docker Engine и Compose Plugin для Linux.

Проверьте установку:

```bash
docker --version
docker compose version
```

### Запуск

Выполните команды из корневой папки проекта:

```bash
docker compose up --build
```

При первом запуске Docker:

1. соберёт backend и frontend;
2. применит миграции базы данных;
3. добавит демонстрационные данные командой `seed_demo`;
4. запустит оба сервиса.

Откройте приложение: <http://localhost:8080>

Остановить приложение можно сочетанием `Ctrl+C`. Если контейнеры были запущены в фоне, используйте:

```bash
docker compose down
```

В Docker используется SQLite внутри контейнера. Поэтому данные из Docker-окружения не являются постоянными после `docker compose down`.

## Локальный запуск без Docker

Для локального запуска понадобятся:

- Python 3.14 или совместимая версия;
- Node.js 24 и npm;
- Git — только если проект ещё не склонирован.

Проверка версий:

```bash
node --version
npm --version
```

### 1. Запуск backend

Создайте виртуальное окружение и установите зависимости. Команда Python зависит от операционной системы:

#### macOS и Linux

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

#### Windows PowerShell

```powershell
cd backend
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

Если PowerShell запрещает запуск скриптов активации, выполните команду в PowerShell от имени текущего пользователя:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

#### Windows Command Prompt (`cmd`)

```bat
cd backend
py -3 -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

После запуска backend доступен по адресу <http://localhost:8000>.

Команда `seed_demo` идемпотентна: её можно выполнять повторно, дубликаты демонстрационных данных не создаются.

### 2. Запуск frontend

Не закрывая терминал с backend, откройте второй терминал в корневой папке проекта:

```bash
cd frontend
npm ci
npm run dev
```

Откройте приложение: <http://localhost:5173>

В режиме разработки Vite проксирует запросы `/api` на backend `http://localhost:8000`.

Сгенерированные TypeScript-типы уже находятся в репозитории, поэтому для обычного запуска frontend дополнительная генерация не нужна. Если API-контракт изменился, обновите типы.

На macOS/Linux:

```bash
cd frontend
npm run generate:types
```

На Windows из папки `frontend`:

```powershell
py ..\backend\manage.py spectacular --file openapi.yaml
npx openapi-typescript openapi.yaml -o src/shared/api/generated.ts
```

## Полезные адреса

При локальном запуске:

- приложение: <http://localhost:5173>;
- REST API: <http://localhost:8000/api/v1/>;
- OpenAPI schema: <http://localhost:8000/api/schema/>;
- Swagger UI: <http://localhost:8000/api/docs/>.

При запуске через Docker приложение доступно на `8080`, а backend — на `8000`:

- приложение: <http://localhost:8080>;
- REST API: <http://localhost:8000/api/v1/>;
- OpenAPI schema: <http://localhost:8000/api/schema/>;
- Swagger UI: <http://localhost:8000/api/docs/>.

## Тесты, проверки и сборка

Backend-команды запускаются из активированного виртуального окружения:

```bash
cd backend
python manage.py check
python manage.py spectacular --validate
python manage.py test catalog
```

Frontend-команды запускаются из папки `frontend`:

```bash
npm test
npm run typecheck
npm run build
```

Проверить, что сгенерированные API-типы соответствуют backend-схеме:

```bash
npm run check:generated
```

На Windows из папки `frontend`:

```powershell
py ..\backend\manage.py spectacular --file openapi.yaml
npx openapi-typescript openapi.yaml -o src/shared/api/generated.ts --check
```

## Переменные окружения

Для локальной разработки используются значения по умолчанию из `backend/config/settings.py`.

При необходимости задайте переменные окружения перед запуском приложения:

- `DJANGO_SECRET_KEY` — секретный ключ Django;
- `DJANGO_ALLOWED_HOSTS` — список разрешённых хостов через запятую;
- `VITE_API_BASE` — базовый URL API frontend, по умолчанию `/api/v1`.

Файл `.env.example` содержит пример настроек. Django не загружает этот файл автоматически, поэтому переменные нужно экспортировать в shell или настроить в конфигурации запуска IDE.

## Структура проекта

```text
backend/     Django-приложение, API, модели, миграции и seed-команда
frontend/    Vue-приложение, страницы, API-клиент и сгенерированные типы
docs/        спецификация, контракт API и архитектурные решения
rules/       правила разработки проекта
```

## Документация

- [`docs/spec.md`](docs/spec.md) — требования и границы MVP;
- [`docs/api-contract.md`](docs/api-contract.md) — контракт REST API;
- [`docs/data-model.md`](docs/data-model.md) — модели и связи;
- [`docs/decisions.md`](docs/decisions.md) — ключевые технические решения;
- [`docs/plan.md`](docs/plan.md) — план реализации.

## Частые проблемы

### Порт занят

Освободите порты `5173`, `8000` или `8080`, либо измените настройки запуска. Для Docker порты задаются в `docker-compose.yml`.

### Не найден `python3` или `py`

Установите Python и используйте команду, соответствующую ОС:

- macOS/Linux: `python3`;
- Windows: `py -3`.

После активации виртуального окружения используйте обычную команду `python`.

### Frontend не видит API

Проверьте, что backend запущен на `http://localhost:8000`, а frontend запускается в отдельном терминале из папки `frontend`.
