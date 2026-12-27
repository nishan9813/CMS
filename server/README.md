# Server (Backend — FastAPI)

Backend service for CMS, structured as a **Modular Monolith with Layered Architecture** using FastAPI.

> **Status:** Core bootstrap and `_template` module skeleton are in place (DB-agnostic). Dependencies are declared in `pyproject.toml` and `requirements.txt` (not installed yet).

## Documentation

- [ARCHITECTURE.md](./ARCHITECTURE.md) — design pattern, layer responsibilities, dependency rules, module blueprint, and engineering conventions.

## Requirements

- Python `>=3.11`
- `uv` (recommended) or `pip`

## Getting Started

Copy the environment file first:

```bash
cp .env.example .env
```

### Option A: Using `uv`

```bash
uv venv
uv pip install -e ".[dev]"
uv run uvicorn app.main:app --app-dir src --reload
```

### Option B: Using `pip` + `venv`

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"   # or: pip install -r requirements.txt
uvicorn app.main:app --app-dir src --reload
```

Interactive docs (disabled when `ENVIRONMENT=production`):

- Swagger UI: `http://127.0.0.1:8000/docs` (responsive layout, persisted auth across reloads, and automatic Bearer token capture from `/auth/login`, `/auth/token`, and `/auth/refresh` responses; cleared on `/auth/logout`)
- ReDoc: `http://127.0.0.1:8000/redoc`
- Health check: `http://127.0.0.1:8000/api/v1/health`

## Running Checks

```bash
pytest
ruff check src tests
mypy src
```

## Project Layout

```text
server/
├── pyproject.toml           # Packaging, dependencies, pytest, ruff, mypy config
├── requirements.txt         # Runtime dependencies for plain pip installs
├── .env.example             # Sample environment configuration
├── alembic/                 # Database migrations (pending DB setup)
│   └── versions/
├── docs/
│   └── adr/                 # Architecture Decision Records
├── scripts/                 # Operational scripts (seed, maintenance, startup)
├── src/
│   └── app/
│       ├── main.py          # App factory (create_app) & ASGI entrypoint
│       ├── core/            # Settings, constants, logging, exceptions, lifespan
│       ├── db/              # Database infrastructure placeholder
│       ├── common/          # Shared schemas, pagination, reusable dependencies
│       ├── api/v1/          # Versioned router aggregation & health endpoints
│       ├── middleware/      # Request ID, access logging, CORS setup
│       ├── integrations/    # External service adapters
│       ├── workers/         # Background task definitions
│       └── modules/
│           └── _template/   # Blueprint module to copy per domain
└── tests/
    ├── conftest.py          # Shared test fixtures
    ├── unit/
    ├── integration/
    └── e2e/
        └── test_health.py   # Health, request ID & error envelope smoke tests
```

## Adding a New Domain Module

1. Copy `src/app/modules/_template/` to `src/app/modules/<domain>/`.
2. Define models, schemas, domain exceptions, repository, service, dependencies, and router.
3. Register the module router in `src/app/api/v1/router.py`.
4. Add unit, integration, and e2e tests under `tests/`.
