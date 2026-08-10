# Data Model

## Overview

```
Artist 1──* Album
Album  *──* Song   (through AlbumTrack with track_number)
```

## Artist

| Field | Type | Constraints |
|-------|------|-------------|
| `id` | integer (PK) | auto |
| `name` | string (max 255) | required, unique, non-blank |
| `created_at` | datetime | auto, read-only |
| `updated_at` | datetime | auto, read-only |

**Delete behavior:** Deleting an artist cascades to their albums (and those albums' tracks). Songs are not deleted.

**Demo data:** Fresh environments may include a curated set of seeded artists (unique by `name`). Seeding does not change the schema; it only inserts rows.

## Album

| Field | Type | Constraints |
|-------|------|-------------|
| `id` | integer (PK) | auto |
| `title` | string (max 255) | required, non-blank |
| `artist_id` | FK → Artist | required, `ON DELETE CASCADE` |
| `year` | integer | required; range **1900–2100** |
| `created_at` | datetime | auto, read-only |
| `updated_at` | datetime | auto, read-only |

**Uniqueness:** No hard unique on `(artist, title, year)` for this assignment (reissues allowed). UI may still warn on duplicates later; not required.

**Delete behavior:** Cascades to `AlbumTrack` rows. Songs remain.

## Song

| Field | Type | Constraints |
|-------|------|-------------|
| `id` | integer (PK) | auto |
| `title` | string (max 255) | required, unique, non-blank |
| `created_at` | datetime | auto, read-only |
| `updated_at` | datetime | auto, read-only |

**Semantics:** A song is a reusable catalog entry. The same song can appear on many albums via `AlbumTrack`.

**Delete behavior:** Cascades to related `AlbumTrack` rows only.

## AlbumTrack (through)

| Field | Type | Constraints |
|-------|------|-------------|
| `id` | integer (PK) | auto |
| `album_id` | FK → Album | required, `ON DELETE CASCADE` |
| `song_id` | FK → Song | required, `ON DELETE CASCADE` |
| `track_number` | integer | required, **≥ 1** |
| `created_at` | datetime | auto, read-only |
| `updated_at` | datetime | auto, read-only |

**Constraints:**

1. `UNIQUE (album_id, track_number)` — one song per track slot on an album.
2. `UNIQUE (album_id, song_id)` — a song appears at most once on a given album.
3. Same `song_id` **may** appear on different albums with different `track_number` values.

**Ordering:** Tracks on an album are ordered by `track_number` ascending.

## Indexes (recommended)

- `Artist.name`
- `Song.title`
- `Album(artist_id, year)`
- `AlbumTrack(album_id, track_number)`
