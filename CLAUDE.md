# TicketRush

Event ticket booking app, built as a learning project for Redis and RabbitMQ.
The architecture in `README.md` is the plan, not the current state. Don't treat any of it as implemented until it's in the code.

## Layout

- `backend/`: Django + DRF, managed by uv. `config/` is the project; apps (`bookings/`) sit next to it.
- `frontend/`: React + TypeScript + Vite, managed by npm.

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
- Vite reads `.env*` from `frontend/`, not the root `.env`. Only `VITE_*` vars reach the browser, so never put secrets in them.
- Frontend code calls relative `/api/...` and `/ws` URLs. In dev, Vite proxies them to Django on port 8000.
  `runserver` can't handle WebSockets, so `/ws` needs an ASGI server (for example Channels or Daphne) first.
- pika's `BlockingConnection` isn't thread-safe. Don't share a connection or channel across request threads.
- RabbitMQ delivers at-least-once, so consumers must be idempotent.

## Before saying a change is done

- Frontend: `npm run lint` and `npm run build`, both from `frontend/`, must pass.
- Backend: `uv run python manage.py check`, `makemigrations --check --dry-run` and `test` must pass, all from `backend/`.

## Working style
- For Redis/RabbitMQ code: explain the pattern and why (acks, TTLs, idempotency, exchange types) before or alongside the code.
- Prefer small steps I can run and inspect (Management UI, redis-cli) over large generated chunks.
