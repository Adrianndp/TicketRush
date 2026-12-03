# TicketRush

Event ticket booking app, built as a learning project for Redis and RabbitMQ.
The architecture in `README.md` is the plan, not the current state. Don't treat any of it as implemented until it's in the code.

## Layout

- `backend/`: Django + DRF, managed by uv. `config/` is the project; apps (`bookings/`) sit next to it.
- `frontend/`: React + TypeScript + Vite, managed by npm.
- `docker-compose.yml`: infra services (postgres, redis, rabbitmq) plus the prod-like `backend` (gunicorn) and `frontend` (nginx serving the Vite build and Django's static files).
  The frontend image copies `staticfiles/` from the backend image, so build it through Compose, not with a plain `docker build frontend/`.

## Development workflow

- Infra runs in Docker, from the repo root: `docker compose up -d postgres redis rabbitmq`. Stop it with `docker compose down` (`-v` also wipes the data volumes).
- Django runs on the host, from `backend/`: `uv run python manage.py runserver` (auto-reload, port 8000).
- The frontend runs on the host, from `frontend/`: `npm run dev` (Vite proxies `/api` to `localhost:8000`).
- The full stack (`docker compose up -d --build`) is only for checking the prod-like setup, at http://localhost:8080.
  - The `backend` container publishes no host port. It's reachable only through nginx on `127.0.0.1:8080`; `localhost:8000` is the host `runserver`, never the container.
  - The `backend` container runs gunicorn with `DEBUG=false` and the code baked into the image. Code changes apply only after `docker compose up -d --build backend`.

## Commands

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
- Postgres holds permanent data (events, seats, bookings). Seat holds are temporary and live only in Redis with a TTL; there is no hold model.
- Run `makemigrations` on the host from `backend/`. The `backend` container has no bind mount, so migration files created inside it are lost.
- The root `.env` holds host-side addresses (Postgres `localhost:5433`, Redis `localhost:6379`, RabbitMQ `localhost:5672`). Compose also reads it for `${...}` interpolation and as the `backend` `env_file`.
  Every host/port setting (`POSTGRES_HOST`/`POSTGRES_PORT`, `REDIS_URL`, `RABBITMQ_URL`) must be overridden in `backend`'s `environment:` with the service name and container port (for example `postgres:5432`).
- A new required env var also has to get a dummy value in the `collectstatic` step of `backend/Dockerfile`, or the image build fails.
- A new Django URL prefix has to be added to the proxied `location` regex in `frontend/nginx.conf`. Otherwise nginx answers with the SPA's `index.html`.
- Containers run as non-root (`app` and `nginx`). Anything written at runtime needs a writable path or a volume.
- Vite reads `.env*` from `frontend/`, not the root `.env`. Only `VITE_*` vars reach the browser, so never put secrets in them.
- Frontend code calls relative `/api/...` and `/ws` URLs. In dev, Vite proxies them to Django on port 8000; in Compose, nginx proxies `/api` only.
  Neither `runserver` nor gunicorn (both WSGI) handles WebSockets. `/ws` needs an ASGI server (for example Channels or Daphne) and an nginx location with upgrade headers.
- pika 1.5 deprecates `BlockingConnection`, which isn't thread-safe. Use the thread-safe `pika.Connection` in new code, and never share a `BlockingConnection` or channel across threads.
- RabbitMQ delivers at-least-once, so consumers must be idempotent.

## Before saying a change is done

- Frontend: `npm run lint` and `npm run build`, both from `frontend/`, must pass.
- Backend: `uv run python manage.py check`, `makemigrations --check --dry-run` and `test` must pass, all from `backend/`.

## Working style
- For Redis/RabbitMQ code: explain the pattern and why (acks, TTLs, idempotency, exchange types) before or alongside the code.
- Prefer small steps I can run and inspect (Management UI, redis-cli) over large generated chunks.
