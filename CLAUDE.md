# TicketRush

Event ticket booking app, built as a learning project for Redis and RabbitMQ.
The architecture in `README.md` is the plan, not the current state. Don't treat any of it as implemented until it's in the code.

## Layout

- `backend/`: Django + DRF, managed by uv. `config/` is the project; apps (`bookings/`) sit next to it.
- `frontend/`: React + TypeScript + Vite, managed by npm.
- `docker-compose.yml`: the full stack, prod-like (gunicorn, plus nginx serving the Vite build and Django's static files), at http://localhost:8080.
  The frontend image copies `staticfiles/` from the backend image, so build it through Compose, not with a plain `docker build frontend/`.
  For day-to-day dev, run only `postgres` in Compose and run Django and Vite on the host.

## Commands

Infra (run from the repo root):

```bash
docker compose up -d --build --wait    # full stack; containers have no hot reload, so rebuild after code changes
docker compose up -d --wait postgres   # DB only, for host dev; needed by any manage.py command that touches the DB
docker compose down                    # add -v to also wipe the DB volume
```

Backend (run from `backend/`):

```bash
uv sync
uv run python manage.py runserver
uv run python manage.py migrate
uv run python manage.py makemigrations
uv run python manage.py startapp <name>
uv run python manage.py check
uv run python manage.py test
uv add <package>                     # never pip install
```

Frontend (run from `frontend/`):

```bash
npm ci
npm run dev
npm run lint
npx tsc -b                           # type-check only
npm run build
```

## Rules and gotchas

- Config comes from the repo-root `.env` (python-dotenv, loaded in `config/settings.py`); env vars already set in the shell/container take precedence. Copy `.env.example` to start.
- Every new setting is read via `os.environ` and added to `.env.example` with a placeholder value.
- Compose reads the same root `.env` for `${...}` interpolation, so the `POSTGRES_*` vars configure both the container and Django.
  A service running inside Compose reaches Postgres at `postgres:5432`, not `localhost:${POSTGRES_PORT}`. Set that in the service's `environment:`, as `backend` does.
- A new required env var also has to get a dummy value in the `collectstatic` step of `backend/Dockerfile`, or the image build fails.
- A new Django URL prefix has to be added to the proxied `location` regex in `frontend/nginx.conf`. Otherwise nginx answers with the SPA's `index.html`.
- Containers run as non-root (`app` and `nginx`). Anything written at runtime needs a writable path or a volume.
- Vite reads `.env*` from `frontend/`, not the root `.env`. Only `VITE_*` vars reach the browser, so never put secrets in them.
- Frontend code calls relative `/api/...` and `/ws` URLs. In dev, Vite proxies them to Django on port 8000; in Compose, nginx proxies `/api` only.
  Neither `runserver` nor gunicorn (both WSGI) handles WebSockets. `/ws` needs an ASGI server (for example Channels or Daphne) and an nginx location with upgrade headers.
- pika's `BlockingConnection` isn't thread-safe. Don't share a connection or channel across request threads.
- RabbitMQ delivers at-least-once, so consumers must be idempotent.

## Before saying a change is done

- Frontend: `npm run lint` and `npm run build`, both from `frontend/`, must pass.
- Backend: `uv run python manage.py check`, `makemigrations --check --dry-run` and `test` must pass, all from `backend/`.

## Working style
- For Redis/RabbitMQ code: explain the pattern and why (acks, TTLs, idempotency, exchange types) before or alongside the code.
- Prefer small steps I can run and inspect (Management UI, redis-cli) over large generated chunks.
