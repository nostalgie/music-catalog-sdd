# Music Catalog

Веб-приложение для каталогизации **исполнителей**, **альбомов** и **песен**, построенное по принципам **Specification-Driven Development (SDD)**. Одна и та же песня может входить в разные альбомы с разными порядковыми номерами.

Сначала зафиксирована спецификация — код является побочным продуктом точного описания системы.

Английская версия: [README.md](README.md).

## Спецификации (SDD)

| Документ | Описание |
|----------|----------|
| [docs/SPEC.md](docs/SPEC.md) | Цели продукта и критерии приёмки |
| [docs/DATA_MODEL.md](docs/DATA_MODEL.md) | Сущности и ограничения |
| [docs/API.md](docs/API.md) | Контракт REST API |
| [docs/UI.md](docs/UI.md) | Экраны и поведение UI |

Спецификации и API docs написаны на английском. Интерфейс UI поддерживает английский и русский (переключатель в шапке).

## Стек

- **Бэкенд:** Python, Django, Django REST Framework, drf-spectacular
- **Фронтенд:** Vue 3 (Composition API), Vite, Pinia, Quasar, vue-i18n (UI: английский / русский), Tailwind CSS
- **Инфраструктура:** Docker Compose, PostgreSQL, GitHub Actions

## Быстрый старт (Docker Compose)

Нужны Docker и Docker Compose.

```bash
docker compose up --build
```

После запуска:

- UI: http://localhost:8080
- API: http://localhost:8000/api/
- Swagger UI: http://localhost:8000/api/docs/

Остановка: `Ctrl+C` или `docker compose down`.

## Локальная разработка

### Бэкенд

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

По умолчанию используется SQLite, если не задан `POSTGRES_HOST`. API: http://127.0.0.1:8000/api/

Загрузка демо-исполнителей (идемпотентно; в Docker также запускается после migrate):

```bash
python manage.py seed_artists
```

В формах и фильтрах альбомов — **умный поиск исполнителей** через `GET /api/artists/?q=`.

Тесты:

```bash
python manage.py test catalog
```

### Фронтенд

```bash
cd frontend
npm install
npm run dev
```

Dev-сервер: http://127.0.0.1:5173 (проксирует `/api` на Django).

Сборка:

```bash
npm run build
```

## Окружение

Скопируйте [.env.example](.env.example) для опциональных настроек. В Docker Compose переменные Postgres для бэкенда задаются автоматически.

## Предметная область

- **Исполнитель (Artist)** — уникальное имя
- **Альбом (Album)** — название, исполнитель, год (1900–2100)
- **Песня (Song)** — уникальное название (можно повторно использовать в альбомах)
- **Трек альбома (Album track)** — песня + номер в альбоме; уникальность по `(album, track_number)` и `(album, song)`

## Лицензия

MIT (тестовое / демо-задание)
