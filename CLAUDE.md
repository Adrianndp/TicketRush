# TicketRush

Event ticket booking app, built as a learning project for Redis and RabbitMQ.

**Status: early skeleton.** The backend is a freshly generated Django project with no models, views or API routes yet. Only `/admin/` is wired up.
`pika` and `redis` are installed but not used yet. The frontend is the Vite React-TS template.
The planned architecture is sketched in `README.md`. None of it is implemented. There is no Docker Compose file, Dockerfile, nginx config, `.env`, test suite or CI yet.
Don't describe planned pieces here as if they exist. Add them to this file once they're in the code.

## Layout

- `backend/`: Django 6.1 + Django REST Framework, Python 3.12, managed by uv (`pyproject.toml`, `uv.lock`, `.venv/`).
  - `config/`: Django project (settings, root `urls.py`, wsgi/asgi).
  - `bookings/`: the only app. New apps must be added to `INSTALLED_APPS` in `config/settings.py`.
  - The database is SQLite at `backend/db.sqlite3` (gitignored).
- `frontend/`: React 19 + TypeScript + Vite 8, using npm (`package-lock.json`). The code is in `src/`.

## Commands

Backend (run from `backend/`):

```bash
uv sync                                   # install deps into backend/.venv
uv run python manage.py runserver         # dev server on http://127.0.0.1:8000
uv run python manage.py migrate           # apply migrations
uv run python manage.py makemigrations    # after changing models
uv run python manage.py startapp <name>   # new app, then add it to INSTALLED_APPS
uv run python manage.py check             # Django system checks
uv run python manage.py test              # Django test runner (no tests yet)
uv add <package>                          # add a dependency (never pip install)
```

There's no linter, formatter or type checker configured for the backend yet.

Frontend (run from `frontend/`):

```bash
npm ci                  # install from lockfile
npm run dev             # Vite dev server on http://localhost:5173
npm run lint            # ESLint (flat config, eslint.config.js)
npx tsc -b              # type-check only (app + node tsconfigs)
npm run build           # tsc -b && vite build -> dist/
```

There's no frontend test runner configured yet.

## Gotchas

- The Vite dev server proxies `/api` to `http://localhost:8000` and `/ws` (WebSocket) to `ws://localhost:8000` (`frontend/vite.config.ts`).
  `runserver` listens on port 8000 by default, which matches. Frontend code should call relative `/api/...` URLs, not absolute hosts.
  No `/api` routes exist yet. `runserver` is WSGI-only, so nothing can answer `/ws` until an ASGI server (for example Channels or Daphne) is added.
- `config/settings.py` doesn't read any env vars. `SECRET_KEY` is the generated insecure key, `DEBUG = True` and `ALLOWED_HOSTS = []`.
  Move these to env vars before anything runs outside localhost or in Docker.
- `envDir` isn't set in `vite.config.ts`, so Vite reads `.env*` from `frontend/`, not the repo root.
  Only `VITE_*` vars reach the browser bundle, so never put secrets in them.
- TypeScript is strict about unused code (`noUnusedLocals`, `noUnusedParameters`), and `erasableSyntaxOnly` bans `enum` and parameter properties.
  `verbatimModuleSyntax` means type-only imports need `import type`.
- pika's `BlockingConnection` isn't thread-safe. Don't share one connection or channel across request threads.
- RabbitMQ delivers at-least-once, so any consumer you add must be idempotent.

## Before saying a change is done

- Frontend: `npm run lint` and `npm run build`, both from `frontend/`, must pass.
- Backend: `uv run python manage.py check`, `makemigrations --check --dry-run` and `test` must pass, all from `backend/`.

## Working style
- For Redis/RabbitMQ code: explain the pattern and why (acks, TTLs, idempotency, exchange types) before or alongside the code.
- Prefer small steps I can run and inspect (Management UI, redis-cli) over large generated chunks.
