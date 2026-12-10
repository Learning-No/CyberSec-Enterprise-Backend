# Authentication foundation

## Endpoints

- `POST /api/v1/auth/register` — creates a learner account.
- `POST /api/v1/auth/login` — verifies credentials and returns a short-lived bearer token.
- `GET /api/v1/auth/me` — returns the authenticated account.
- `GET /api/v1/users/` — administrator-only account listing.
- `PATCH /api/v1/users/{user_id}/role` — administrator-only role assignment.
- `PATCH /api/v1/users/{user_id}/status` — administrator-only account activation control.

## Security properties

- Passwords are hashed using the recommended Argon2 configuration from pwdlib.
- Access tokens are signed with a server-side secret and expire after 30 minutes by default.
- New registrations are always assigned the `learner` role. Public registration cannot select a privileged role.
- Inactive accounts are rejected.
- Login failures use a generic message to avoid revealing whether an email exists.
- Protected routes require a valid bearer token.
- Administrative routes enforce the admin role on the server.

## Local setup

1. Copy `.env.example` to `.env`.
2. Replace `POSTGRES_PASSWORD` and use the same password in `DATABASE_URL`.
3. Replace `JWT_SECRET_KEY` with a unique random secret of at least 32 characters. Never commit the real `.env` file.
4. Start PostgreSQL with `docker compose up -d db`.
5. Install dependencies with `pip install -r requirements.txt`.
6. Apply schema migrations with `alembic upgrade head`.
7. Start the API with `uvicorn app.main:app --reload`.

## Before production

Add login rate limiting, email verification, password reset, refresh-token/session revocation, immutable security audit events, secrets management, HTTPS, origin-specific CORS, monitoring, backup/restore tests, and automated integration tests. The current bearer token is returned in the JSON response; a production browser deployment should consider a secure HttpOnly cookie design with CSRF protection.
