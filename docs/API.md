# API Specification

Base URL: `/api/`

Format: JSON. No authentication.

Interactive docs: `/api/docs/` (Swagger UI). Schema: `/api/schema/`.

## Conventions

- List endpoints support pagination: `?page=` and optional `?page_size=` (default 20, max 100).
- Search: `?q=` — case-insensitive substring match on the primary name/title field.
- Errors: DRF default shape, e.g. `{"field": ["message"]}` or `{"detail": "..."}`.
- Timestamps: ISO 8601 UTC.

## Artists

### `GET /api/artists/` (list + suggest)

This endpoint is the **artist suggest API** for UI typeahead as well as the artists list page.

Query:

| Param | Description |
|-------|-------------|
| `q` | Optional. Case-insensitive substring match on `name` (`icontains`). Empty / omitted → first page in alphabetical order by name. |
| `page` | Pagination page (default 1). |
| `page_size` | Page size (default **20**, max **100**). Autocomplete should use `page_size=20`. |

Designed for debounce-friendly calls (~300ms) from the UI while the user types.

Response `200`:

```json
{
  "count": 1,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 1,
      "name": "Radiohead",
      "created_at": "2026-01-01T12:00:00Z",
      "updated_at": "2026-01-01T12:00:00Z"
    }
  ]
}
```

### `POST /api/artists/`

Body: `{ "name": "Radiohead" }`

Response `201`: artist object. `400` on blank/duplicate name.

### `GET /api/artists/{id}/`

Response `200`: artist object. `404` if missing.

### `PUT /api/artists/{id}/` / `PATCH /api/artists/{id}/`

Body: `{ "name": "..." }`

### `DELETE /api/artists/{id}/`

Response `204`. Cascades albums/tracks.

### Demo seed (not HTTP)

- Curated demo names live in `backend/catalog/data/artists_seed.json` (well-known public artist names for demos; not a full external catalog dump).
- Load with: `python manage.py seed_artists`
- Behavior: **idempotent** — creates missing artists by unique `name`, skips existing.
- Docker Compose backend entrypoint runs `seed_artists` after migrations so a fresh stack has demo artists.

---

## Albums

### Album object

```json
{
  "id": 1,
  "title": "OK Computer",
  "artist": 1,
  "artist_name": "Radiohead",
  "year": 1997,
  "tracks": [
    {
      "id": 10,
      "song": 5,
      "song_title": "Airbag",
      "track_number": 1
    }
  ],
  "created_at": "...",
  "updated_at": "..."
}
```

`tracks` is included on **retrieve** and on list when useful; list may omit `tracks` or include them — **implementation: include `tracks` on retrieve only; list returns summary without nested tracks** (`track_count` integer instead).

### List album (summary)

```json
{
  "id": 1,
  "title": "OK Computer",
  "artist": 1,
  "artist_name": "Radiohead",
  "year": 1997,
  "track_count": 12,
  "created_at": "...",
  "updated_at": "..."
}
```

### `GET /api/albums/`

Query:

| Param | Description |
|-------|-------------|
| `q` | Substring match on album title |
| `artist` | Filter by artist id |
| `year` | Exact year |
| `page`, `page_size` | Pagination |

### `POST /api/albums/`

Body:

```json
{
  "title": "OK Computer",
  "artist": 1,
  "year": 1997
}
```

Optional nested create of tracks:

```json
{
  "title": "OK Computer",
  "artist": 1,
  "year": 1997,
  "tracks": [
    { "song": 5, "track_number": 1 }
  ]
}
```

### `GET /api/albums/{id}/`

Full album with `tracks` ordered by `track_number`.

### `PUT/PATCH /api/albums/{id}/`

Update `title`, `artist`, `year`. Nested `tracks` replacement is **not** required on PUT; use track endpoints below.

### `DELETE /api/albums/{id}/`

Response `204`.

---

## Album tracks

### `POST /api/albums/{id}/tracks/`

Body: `{ "song": 5, "track_number": 1 }`

Response `201`: track object.

`400` if track number invalid, duplicate track number, or song already on album.

### `PATCH /api/albums/{album_id}/tracks/{track_id}/`

Body: `{ "track_number": 3 }` and/or `{ "song": 8 }`

### `DELETE /api/albums/{album_id}/tracks/{track_id}/`

Response `204`.

---

## Songs

### Song object

```json
{
  "id": 5,
  "title": "Airbag",
  "album_count": 2,
  "created_at": "...",
  "updated_at": "..."
}
```

### `GET /api/songs/`

Query: `q`, `page`, `page_size`.

### `POST /api/songs/`

Body: `{ "title": "Airbag" }`

### `GET /api/songs/{id}/`

### `PUT/PATCH /api/songs/{id}/`

### `DELETE /api/songs/{id}/`

---

## Validation summary

| Rule | HTTP |
|------|------|
| Blank name/title | 400 |
| Duplicate artist/song name | 400 |
| Year outside 1900–2100 | 400 |
| `track_number` < 1 | 400 |
| Duplicate `(album, track_number)` | 400 |
| Duplicate `(album, song)` | 400 |
| Missing FK | 400 / 404 |
