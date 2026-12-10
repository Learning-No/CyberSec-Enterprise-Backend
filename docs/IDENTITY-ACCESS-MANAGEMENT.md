# Identity and access management

## Roles

- `learner`: default role assigned to every public registration.
- `instructor`: reserved for staff accounts provisioned by an administrator.
- `admin`: reserved for platform administrators.

The API uses a reusable server-side role dependency. UI visibility is not authorization; protected operations must check permissions in the API.

## Administrator endpoints

- `GET /api/v1/users/` — list accounts with bounded pagination.
- `PATCH /api/v1/users/{user_id}/role` — assign learner, instructor, or admin.
- `PATCH /api/v1/users/{user_id}/status` — activate or deactivate an account.

Only an active admin account can call these endpoints. An administrator cannot change their own role or deactivate their own account through these routes.

## Initial administrator provisioning

There is intentionally no public admin-registration endpoint. Before deploying, provision the first administrator through a reviewed, one-time operational procedure after creating the initial learner record. Do not expose database credentials or create an unauthenticated bootstrap endpoint.

## Remaining hardening

Add immutable audit events for role/status changes, multi-admin approval for sensitive changes where appropriate, instructor-to-course assignment checks, session revocation, and automated authorization integration tests before production.
