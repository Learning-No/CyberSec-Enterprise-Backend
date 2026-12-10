# EOSP API deployment guide

This repository can be run as a Docker container with PostgreSQL as a separate managed service.

## Container contract

- Build context: repository root
- Dockerfile: `Dockerfile`
- HTTP port: `8000` (the container also honors the hosting platform's `PORT` variable)
- Health check: `/health`
- API prefix: `/api/v1`
- Startup: apply Alembic migrations, then start Uvicorn

Deploy one API instance for the initial release. The container startup command applies database migrations; coordinate migrations as a one-time release step before scaling to multiple API replicas.

## Required environment variables

| Variable | Purpose |
| --- | --- |
| `DATABASE_URL` | PostgreSQL async connection URL, using `postgresql+asyncpg://` |
| `JWT_SECRET_KEY` | Private random signing secret, at least 32 characters |
| `CORS_ORIGINS` | Comma-separated exact browser origins |
| `ENVIRONMENT` | Set to `production` on the hosted service |
| `PORT` | Optional; supplied by many container hosts |

Use a hosting provider's secret manager for credentials. Never commit production values or place secrets in frontend `NEXT_PUBLIC_*` variables.

## Database

Provision PostgreSQL 16 or a compatible managed PostgreSQL service. Use the provider's private/internal database URL when the API and database share a hosting network. Enable automated backups and restrict database access to the API service.

## CORS and frontend

For the GitHub Pages site, allow the browser origin:

```
https://learning-no.github.io
```

The origin does not include the repository path. Add any local development origin only when needed.

After the API has a public HTTPS URL, configure the frontend repository variable `NEXT_PUBLIC_API_BASE_URL` with the complete API base URL, for example:

```
https://YOUR-API-HOST.example/api/v1
```

The frontend Pages workflow reads this variable at build time. Trigger a new Pages deployment after changing it. Until it is configured, API-backed frontend actions should report that the API endpoint is not configured.

## Release checklist

- [ ] Provision PostgreSQL and verify backups.
- [ ] Set a unique JWT signing secret (32+ characters).
- [ ] Set `DATABASE_URL` to the private database connection URL.
- [ ] Set `CORS_ORIGINS=https://learning-no.github.io`.
- [ ] Set `ENVIRONMENT=production`.
- [ ] Deploy the container and wait for `/health` to pass.
- [ ] Verify migrations completed in startup logs.
- [ ] Set frontend Actions variable `NEXT_PUBLIC_API_BASE_URL` to the HTTPS API URL ending in `/api/v1`.
- [ ] Rebuild and deploy the frontend.
- [ ] Test registration, login, `/auth/me`, lesson retrieval, progress, and assessment submission using test accounts.
- [ ] Confirm that protected endpoints reject unauthenticated users and that learner accounts cannot access instructor/admin endpoints.

Do not declare the platform production-ready until authentication/session hardening, rate limiting, security review, monitoring, backups, and end-to-end tests are complete.
