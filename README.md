# EOSP — Backend

The FastAPI service and PostgreSQL-backed business logic for the Enterprise Offensive Security Program (EOSP).

## Stack

- Python 3.12
- FastAPI and Uvicorn
- PostgreSQL 16
- SQLAlchemy async and Alembic migrations
- JWT authentication and role-based authorization

## Run the complete API locally

1. Install Docker Desktop (or Docker Engine with the Compose plugin).
2. Copy the environment template:

   ```bash
   cp .env.example .env
   ```

   On Windows PowerShell:

   ```powershell
   Copy-Item .env.example .env
   ```

3. Edit `.env`. Set unique values for `POSTGRES_PASSWORD` and `JWT_SECRET_KEY`. The JWT secret must be at least 32 characters. Do not commit the real `.env` file.
4. Start the database and API:

   ```bash
   docker compose up --build -d
   ```

5. Check the API health endpoint and interactive API documentation:

   - Health: http://localhost:8000/health
   - OpenAPI docs: http://localhost:8000/docs

The API container waits for PostgreSQL, applies Alembic migrations, and then starts Uvicorn. The database volume persists across container restarts.

To inspect startup logs:

```bash
docker compose logs -f api
```

To stop the services without deleting database data:

```bash
docker compose down
```

To permanently remove the local database volume as well, use `docker compose down -v`.

## Frontend connection

For local frontend development, set this in the frontend `.env.local`:

```env
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000/api/v1
```

The browser origin must be included in backend `CORS_ORIGINS`. For the published GitHub Pages frontend, include `https://learning-no.github.io` in the hosted API's CORS allowlist and configure the frontend repository Actions variable `NEXT_PUBLIC_API_BASE_URL` to the public API base URL ending in `/api/v1`.

## Deployment

See [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) for container hosting, environment variables, database requirements, CORS and health checks.

## Security baseline

- Keep production secrets in the hosting provider's secret manager.
- Use a managed PostgreSQL database with backups and TLS where supported.
- Enforce authorization in the API for every protected operation.
- Keep JWT signing keys private and rotate them through a planned session invalidation process.
- Restrict CORS to the exact frontend origins that need access.
- Do not expose database ports or lab infrastructure to the public internet.
- Configure HTTPS, rate limiting, monitoring and dependency updates before production use.

## Current readiness

The repository includes API routes, database models, migrations, tests and a Docker-based local runtime. A successful CI run does not mean a public API has been deployed. Hosting, production database provisioning, secret configuration, backup policy and end-to-end browser verification remain deployment tasks.
