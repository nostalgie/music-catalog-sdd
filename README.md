# Music Catalog

Specification-Driven web app for cataloging **artists**, **albums**, and **songs**. The same song can appear on multiple albums with different track numbers.

Built as a product-engineering exercise: specs first, code as the byproduct.

The web UI supports **English** and **Russian** (header language switcher). Specs and API docs stay English.

Русская версия: [README_RU.md](README_RU.md).

## Specifications (SDD)

| Document | Description |
|----------|-------------|
| [docs/SPEC.md](docs/SPEC.md) | Product goals and acceptance criteria |
| [docs/DATA_MODEL.md](docs/DATA_MODEL.md) | Entities and constraints |
| [docs/API.md](docs/API.md) | REST API contract |
| [docs/UI.md](docs/UI.md) | Screens and UX behavior |

## Stack

- **Backend:** Python, Django, Django REST Framework, drf-spectacular
- **Frontend:** Vue 3 (Composition API), Vite, Pinia, Quasar, vue-i18n (UI: English / Russian), Tailwind CSS
- **Infra:** Docker Compose, PostgreSQL, GitHub Actions

## Quick start (Docker Compose)

Requires Docker and Docker Compose.

```bash
docker compose up --build
```

Then open:

- UI: http://localhost:8080
- API: http://localhost:8000/api/
- Swagger UI: http://localhost:8000/api/docs/

Stop with `Ctrl+C` or `docker compose down`.

## Local development

### Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Uses SQLite by default when `POSTGRES_HOST` is unset. API at http://127.0.0.1:8000/api/

Seed demo artists (idempotent; also runs automatically in Docker after migrate):

```bash
python manage.py seed_artists
```

Album forms and filters use a **searchable artist autocomplete** backed by `GET /api/artists/?q=`.

Run tests:

```bash
python manage.py test catalog
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Dev server: http://127.0.0.1:5173 (proxies `/api` to the Django server).

Production build:

```bash
npm run build
```

## Environment

Copy [.env.example](.env.example) for optional overrides. Docker Compose injects Postgres settings for the backend service automatically.

## Domain notes

- **Artist** — unique name
- **Album** — title, artist, year (1900–2100)
- **Song** — unique title (reusable across albums)
- **Album track** — song + track number on an album; unique per `(album, track_number)` and `(album, song)`

## License

MIT (assignment / demo project)
