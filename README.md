# EOSP — Backend

The API and business-logic service for the Enterprise Offensive Security Program (EOSP).

## Stack
- Python
- FastAPI
- PostgreSQL
- SQLAlchemy and Alembic
- JWT-based authentication and role-based authorization

## Responsibilities
- Authentication and account lifecycle
- Learner, instructor, and administrator permissions
- Curriculum and progress APIs
- Assignment workflows
- Security audit events
- Controlled integration with isolated learning labs

## Local development
See the application setup guide once the API foundation is committed. Configure secrets through environment variables; never commit real credentials.

## Security baseline
- Validate all input server-side.
- Hash passwords with a suitable password-hashing algorithm.
- Enforce authorization on every protected endpoint.
- Keep audit records for security-sensitive actions.
- Rate-limit authentication endpoints.
- Do not expose lab infrastructure directly to the public internet.

## Repository status
Initial repository setup. Production readiness requires automated tests, migration verification, dependency review, security testing, and deployment validation.
