# REST API-контракт

Базовый путь: `/api/v1`.

Формат тела запросов и ответов: `application/json`.

Основные списочные GET-запросы используют пагинацию по страницам с размером
6 элементов. Параметр страницы — `page`:

```json
{
  "count": 42,
  "next": "http://localhost:8000/api/v1/albums/?page=2",
  "previous": null,
  "results": []
}
```

Пагинация применяется к `GET /artists/`, `GET /songs/` и `GET /albums/`.
`POST /albums/{album_id}/tracks/reorder/` является исключением: он возвращает
обычный JSON-массив треков без обёртки пагинации.

Машинный контракт генерируется backend через OpenAPI 3:

```text
GET /api/schema/  — OpenAPI schema
GET /api/docs/    — Swagger UI
```

Frontend генерирует TypeScript-типы из `/api/schema/` с помощью `openapi-typescript`.
При изменении API одновременно обновляются schema, generated types, frontend и тесты.

## Формат ошибки

```json
{
  "detail": "Track number is already used in this album.",
  "code": "track_number_conflict",
  "fields": {
    "track_number": ["Choose another number."]
  }
}
```

`fields` может отсутствовать для общей ошибки.

## Artists

```text
GET    /artists/
POST   /artists/
GET    /artists/{id}/
PATCH  /artists/{id}/
DELETE /artists/{id}/
```

Список поддерживает поиск по имени:

```text
/artists/?search=beat
```

Создание и изменение:

```json
{ "name": "The Beatles" }
```

## Songs

```text
GET    /songs/
POST   /songs/
GET    /songs/{id}/
PATCH  /songs/{id}/
DELETE /songs/{id}/
```

Список поддерживает поиск по названию:

```text
/songs/?search=karma
```

Создание и изменение:

```json
{ "title": "Come Together" }
```

## Albums

```text
GET    /albums/
POST   /albums/
GET    /albums/{id}/
PATCH  /albums/{id}/
DELETE /albums/{id}/
```

Создание и изменение:

```json
{
  "title": "Abbey Road",
  "artist_id": 1,
  "release_year": 1969
}
```

Список альбомов поддерживает query-параметры:

```text
/albums/?search=abbey&artist_id=1&release_year=1969
```

Элемент альбома возвращает треки в порядке `track_number`:

```json
{
  "id": 1,
  "title": "Abbey Road",
  "artist": { "id": 1, "name": "The Beatles" },
  "release_year": 1969,
  "tracks": [
    {
      "id": 10,
      "track_number": 1,
      "song": { "id": 7, "title": "Come Together" }
    }
  ]
}
```

## Album tracks

```text
POST   /albums/{album_id}/tracks/
POST   /albums/{album_id}/tracks/reorder/
PATCH  /albums/{album_id}/tracks/{track_id}/
DELETE /albums/{album_id}/tracks/{track_id}/
```

Добавление:

```json
{
  "song_id": 7,
  "track_number": 1
}
```

Изменение номера:

```json
{ "track_number": 2 }
```

Изменение порядка треков:

```json
{ "track_ids": [12, 10, 11] }
```

Массив должен содержать каждый трек альбома ровно один раз. Backend назначает
позиции `1..N` в переданном порядке атомарно и возвращает массив обновлённых
треков:

```json
[
  {
    "id": 12,
    "track_number": 1,
    "song": { "id": 7, "title": "Come Together" }
  }
]
```

## Статусы

- `200 OK` — успешное чтение или изменение;
- `201 Created` — успешное создание;
- `204 No Content` — успешное удаление;
- `400 Bad Request` — ошибка входных данных;
- `404 Not Found` — сущность не найдена;
- `409 Conflict` — конфликт уникальности или состояния.

## Правила контракта

- Backend не принимает неизвестные критичные поля молча.
- Frontend использует только поля, описанные здесь.
- При изменении формата ответа одновременно обновляются документация и тесты.
