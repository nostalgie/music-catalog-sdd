# Product Specification: Music Catalog

## Goal

A web application for cataloging music albums. Users manage **artists**, **albums**, and **songs**, and place the same song on multiple albums with different track numbers.

This product is built with **Specification-Driven Development (SDD)**: the documents in `docs/` define behavior; application code implements them.

## Personas

- **Catalog editor** — adds and maintains artists, albums, songs, and track listings. No authentication is required for this assignment.

## Core entities

| Entity | Description |
|--------|-------------|
| Artist | A performer or band identified by a unique name. |
| Album | A release with a title, one primary artist, and a release year. |
| Song | A musical work identified by a unique title (logical work, not a recording). |
| Album track | Placement of a song on an album with a positive track number. |

## Functional requirements

1. **CRUD artists** — create, list, search by name, update, delete.
2. **CRUD albums** — create, list, search by title, filter by artist and/or year, update, delete.
3. **CRUD songs** — create, list, search by title, update, delete.
4. **Manage album tracks** — add a song to an album with a track number, change track number, remove song from album.
5. **Reuse songs** — the same song may appear on different albums with different track numbers.
6. **Browse album detail** — view album metadata and its tracks ordered by track number.
7. **API documentation** — OpenAPI schema and interactive Swagger UI.
8. **UI languages** — the web UI supports English and Russian; users can switch language in the header; choice persists across reloads (see [UI.md](UI.md)).
9. **Demo artist seed** — the app ships a curated demo set of well-known artist names loadable via management command (and on Docker startup); seeding is idempotent (see [API.md](API.md)).
10. **Artist autocomplete** — album create/edit and album list artist filter use a typeahead that fetches suggestions from the backend (`GET /api/artists/?q=`), not a full in-memory list of all artists (see [UI.md](UI.md)).

## Acceptance criteria

- [ ] Local run instructions work (venv + npm, and `docker compose up`).
- [ ] Artists, albums, and songs support full CRUD via API and UI.
- [ ] Album tracks enforce unique track numbers per album and unique song-per-album.
- [ ] Search (`q`) and album filters (`artist`, `year`) behave as specified in [API.md](API.md).
- [ ] UI matches screens described in [UI.md](UI.md).
- [ ] UI is available in English and Russian with a header language switcher; locale persists in `localStorage` and defaults from the browser (fallback `en`).
- [ ] Demo artists can be seeded idempotently (`manage.py seed_artists`); Docker entrypoint runs the seed after migrate.
- [ ] Album artist fields use backend-driven autocomplete (typeahead + `q`), not a static dump of all artists in the client.
- [ ] OpenAPI available at `/api/schema/` and Swagger UI at `/api/docs/`.
- [ ] CI runs backend tests and frontend build on push/PR.

## Non-goals

- User accounts, authentication, or authorization
- Audio files, cover art uploads, or playback
- Multi-artist albums or featured artists
- Public deployment / cloud hosting
- Advanced pagination UX beyond API defaults
- Live third-party music catalog APIs (MusicBrainz, Spotify, etc.) at runtime

## Stack (implementation)

| Layer | Technology |
|-------|------------|
| Backend | Python, Django, Django REST Framework, drf-spectacular |
| Frontend | Vue 3 (Composition API), Vite, Pinia, Quasar, vue-i18n, Tailwind CSS |
| Infra | Docker, Docker Compose, GitHub Actions |
| Local DB | SQLite (bare metal) / PostgreSQL (Compose) |
