# Модель данных

## Сущности

### Artist

| Поле | Тип | Ограничения |
|---|---|---|
| `id` | integer | primary key |
| `name` | string | required, trimmed, non-empty |
| `created_at` | datetime | generated |
| `updated_at` | datetime | generated |

### Album

| Поле | Тип | Ограничения |
|---|---|---|
| `id` | integer | primary key |
| `title` | string | required, trimmed, non-empty |
| `artist_id` | relation | required, existing Artist |
| `release_year` | integer | four-digit year, not in the future |
| `created_at` | datetime | generated |
| `updated_at` | datetime | generated |

### Song

| Поле | Тип | Ограничения |
|---|---|---|
| `id` | integer | primary key |
| `title` | string | required, trimmed, non-empty |
| `created_at` | datetime | generated |
| `updated_at` | datetime | generated |

### AlbumTrack

| Поле | Тип | Ограничения |
|---|---|---|
| `id` | integer | primary key |
| `album_id` | relation | required, existing Album |
| `song_id` | relation | required, existing Song |
| `track_number` | positive integer | required |
| `created_at` | datetime | generated |

## Ограничения

- `AlbumTrack(album_id, track_number)` unique.
- `AlbumTrack(album_id, song_id)` unique.
- `Album.artist_id` — many albums принадлежат одному исполнителю.
- `AlbumTrack` — связь many-to-many между альбомами и песнями с дополнительным атрибутом `track_number`.
- API-валидаторы обрезают пробелы и запрещают пустые названия.
- Удаление исполнителя с альбомами и песни, используемой в альбомах, запрещено и возвращает `409 Conflict`.
- При удалении альбома связанные `AlbumTrack` удаляются каскадно.

## Почему номер не хранится в Song

Песня является общей сущностью. Номер — свойство конкретного включения песни в конкретный альбом. Поэтому он хранится в `AlbumTrack`.

## Допущение

Одна песня не может повторяться дважды в одном альбоме. Если бизнес-требования изменятся, ограничение `AlbumTrack(album_id, song_id)` нужно будет пересмотреть.
