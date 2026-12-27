# Backend Architecture & Design Pattern

The CMS backend follows a **Modular Monolith with Layered Architecture** tailored for FastAPI.

Why this pattern:

- **Feature cohesion:** Everything belonging to a domain (e.g., `auth`, `users`, `content`, `media`) lives together under `src/app/modules/<domain>/` instead of being scattered across global `routers/`, `services/`, and `models/` folders.
- **Clear separation of concerns:** HTTP transport, business logic, data access, and database models each have a single responsibility.
- **Easy to test:** Services depend on repository abstractions/interfaces, so business rules can be unit-tested without hitting a real database or HTTP server.
- **Future-proof:** Keeps operational simplicity of a single deployable service while maintaining clean module boundaries that can be extracted into separate services later if needed.

---

## 1. Request Lifecycle & Dependency Direction

Dependencies must flow strictly **downward** (outer layer → inner layer). Lower layers must never import from higher layers.

```mermaid
flowchart TD
    Client["HTTP Client"] --> MW["Middleware\n(Request ID, Logging, CORS, Security)"]
    MW --> API["API Router (/api/v1)\n(Aggregates module routers)"]
    API --> Router["Module Router\n(Validation, AuthZ, HTTP Status, OpenAPI)"]
    Router --> Service["Module Service\n(Business Rules & Use Cases)"]
    Service --> Repo["Module Repository\n(Queries & Persistence)"]
    Service --> Int["Integrations\n(Storage, Email, Cache, Search)"]
    Repo --> Model["ORM Models / Database"]
    Service -.->|uses| DTO["Pydantic Schemas (DTOs)"]
    Router -.->|uses| DTO
```

### Strict Dependency Rules

| Layer | May Import From | Must NOT Import From |
| --- | --- | --- |
| **Router** | `schemas`, `service`, `dependencies`, `common`, `core` | `repositories`, `models`, raw DB sessions for querying |
| **Service** | `repositories`, `schemas`, `models`, `exceptions`, `integrations`, `common`, `core` | `router`, FastAPI `Request`/`Response`/`HTTPException` |
| **Repository** | `models`, `db`, `common` | `router`, `service`, `schemas` (input DTOs), FastAPI types |
| **Models** | `db` base classes, `common` enums/mixins | `router`, `service`, `repositories`, `schemas` |
| **Schemas** | `common` base schemas, domain enums | `router`, `service`, `repositories`, `db` session |
| **Core / Common** | Standard library, shared config/utilities | Any domain module (`modules/*`) |

> **Key rule:** Services raise **domain exceptions** (e.g., `EntityNotFoundError`, `ConflictError`), never `HTTPException`. A global exception handler in `core/` maps domain exceptions to consistent HTTP status codes and JSON error envelopes.

---

## 2. Top-Level Package Responsibilities (`src/app/`)

- **`core/`** — Application-wide cross-cutting concerns:
  - `config` (typed environment settings, validated at startup)
  - `security` (password hashing, token signing/verification)
  - `logging` (structured JSON logging & context binding)
  - `exceptions` (base domain exceptions + global FastAPI exception handlers)
  - `constants` (shared constants and enums)
  - `lifespan` (startup/shutdown hooks for DB pools, Redis, HTTP clients)
- **`db/`** — Persistence infrastructure:
  - Async/sync engine and session factory
  - Declarative base model and reusable mixins (UUID/ID, timestamps, soft delete)
  - Transaction / Unit of Work boundary helper
- **`common/`** — Reusable, domain-agnostic building blocks:
  - Base response envelope & pagination schemas
  - Common FastAPI dependencies (e.g., pagination params)
  - Pure utility functions (datetime, slugs, formatting)
- **`api/v1/`** — Versioned API entry point:
  - Aggregates routers from all modules under `/api/v1`
  - System endpoints (e.g., `/health`, `/ready`)
  - Future breaking API changes go into `api/v2/` without breaking `v1` clients
- **`middleware/`** — HTTP cross-cutting pipeline:
  - Request/correlation ID propagation
  - Access logging & latency timing
  - CORS & security headers
  - Rate limiting hooks
- **`integrations/`** — Adapters for external systems (object storage/S3, email/SMTP, cache/Redis, search engine). Keeping these behind thin adapter interfaces prevents vendor lock-in and simplifies mocking in tests.
- **`workers/`** — Background task definitions and async job orchestration (kept separate from request/response paths).
- **`modules/`** — Domain/feature modules, each following the blueprint below.

---

## 3. Domain Module Blueprint (`src/app/modules/_template/`)

Copy `_template/` for each domain (e.g., `auth`, `users`, `content`, `media`, `categories`, `roles`). Start with single files per layer; promote a file to a subpackage only when it grows too large to navigate comfortably.

```text
modules/<domain>/
├── router.py        # Thin HTTP controllers (routes, status codes, summaries, response_model)
├── schemas.py       # Pydantic request/response DTOs (Create, Update, Response, Filters)
├── service.py       # Business logic, orchestration, domain rule checks, transactions
├── repository.py    # Data access layer (CRUD & domain queries only)
├── models.py        # ORM / database table definitions for this domain
├── dependencies.py  # Domain-specific FastAPI dependencies (auth guards, service factories)
└── exceptions.py    # Domain-specific exceptions (subclassing core base exceptions)
```

### Cross-Module Communication Rule

Modules must **not** reach directly into another module's `repository.py` or `models.py` for business operations. Interact through the other module's **service** interface (or domain events when decoupling side effects).

---

## 4. Planned Patterns & Conventions

- **Dependency Injection (FastAPI `Depends`):** Wire DB sessions, repositories, services, and current-user context via dependencies so production code and tests can override them cleanly.
- **Repository + Unit of Work:** Repositories encapsulate query logic and flush changes; services (or a Unit of Work helper) own commit/rollback transaction boundaries across multiple repository operations.
- **Strict DTO Separation:** Never return ORM models directly from routers. Always map to explicit Pydantic response schemas to prevent leaking internal fields and keep OpenAPI contracts stable.
- **API Versioning & Error Format:** Prefix routes with `/api/v1/...`, use plural nouns for resources, proper HTTP verbs/status codes, and a single standardized error response structure across all endpoints.
- **Config Validation:** Load all environment variables through a single typed settings object at boot so missing/invalid config fails fast.
- **Migrations Discipline:** All schema changes go through `alembic/versions/` — never auto-mutate production schemas at app startup.
- **Testing Pyramid:**
  - `tests/unit/` — fast, isolated tests for services and pure utilities (mocked repositories/integrations).
  - `tests/integration/` — real test database / container tests verifying repositories, migrations, and external adapters.
  - `tests/e2e/` — full HTTP lifecycle tests covering auth, validation, error envelopes, and critical CMS flows.
- **Architecture Decision Records (`docs/adr/`):** Record non-trivial technical choices (DB selection, auth strategy, caching, storage) as short dated markdown notes.
