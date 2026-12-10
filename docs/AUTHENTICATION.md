# Authentication foundation

## Endpoints

- `POST /api/v1/auth/register` — creates a learner account.
- `POST /api/v1/auth/login` — verifies credentials and returns a short-lived bearer token.
- `GET /api/v1/auth/me` — returns the authenticated account.

## Security properties

- Passwords are hashed using the recommended Argon2 configuration from pwdlib.
- Access tokens are signed with a server-side secret and expire after 30 minutes by default.
- New registrations are always assigned the `learner` role. Public registration cannot select a privileged role.
- Inactive accounts are rejected.
- Login failures use a generic message to avoid revealing whether an email exists.
- Protected routes require a valid bearer token.

## Local setup

1. Copy `.env.example` to `.env`.
2. Set `JWT_SECRET_KEY` to a unique random secret of at least 32 characters. Never commit it.
3. Set `POSTGRES_PASSWORD` in the shell environment.
4. Start PostgreSQL with `docker compose up -d db`.
5. Install dependencies with `pip install -r requirements.txt`.
6. Apply schema migrations with `alembic upgrade head`.
7. Start the API with `uvicorn app.main:app --reload`.

## Before production

Add login rate limiting, email verification, password reset, refresh-token/session revocation, security audit events, secrets management, HTTPS, origin-specific CORS, monitoring, backup/restore tests, and automated integration tests. The current bearer token is returned in the JSON response; a production browser deployment should consider a secure HttpOnly cookie design with CSRF protection.
