# Архитектурные правила

## Целевая архитектура

- Backend: Django + Django REST Framework.
- Frontend: Vue 3, Composition API, Vite.
- База данных: SQLite для минимального локального запуска.
- Машинный контракт между частями приложения: OpenAPI 3 schema, генерируемая backend.
- Человекочитаемое описание контракта: `docs/api-contract.md`.
- Frontend не должен обращаться к базе данных напрямую.

## Границы ответственности

- Модели и ограничения данных — backend/database.
- Формат API и серверная валидация — backend.
- Навигация, отображение и локальное состояние формы — frontend.
- Общее клиентское состояние вводится только при наличии нескольких потребителей.
- Тесты проверяют поведение, а не внутреннюю структуру реализации.

## Frontend FSD

Frontend использует минимальную Feature-Sliced Design структуру:

```text
src/app       # bootstrap, router, global styles
src/pages     # страницы
src/widgets   # крупные составные блоки
src/features  # пользовательские действия
src/entities  # доменные сущности
src/shared    # API, generated types, UI и утилиты
```

Зависимости направлены только вниз: `app → pages → widgets → features → entities → shared`.
Не создавать слой или абстракцию без реального потребителя.

## OpenAPI и generated types

- Backend публикует schema на `/api/schema/` и Swagger UI на `/api/docs/`.
- `openapi-typescript` генерирует frontend-типы из schema.
- Сгенерированные типы хранятся в frontend и проверяются через `openapi-typescript --check`.
- API-типы вручную во frontend не дублируются.

## Минимальная структура

Допускается обычная структура Django-приложения и Vue-приложения. Не создавать отдельные слои `repository`, `factory`, `facade` или `service` для одной простой операции.

## Изменение контракта

Изменение модели, endpoint, поля ответа или правила валидации требует одновременного обновления:

- `docs/data-model.md`;
- `docs/api-contract.md`;
- OpenAPI schema и generated frontend types;
- backend;
- frontend;
- соответствующих тестов.
