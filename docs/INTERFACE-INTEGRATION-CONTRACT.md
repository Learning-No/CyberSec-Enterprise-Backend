# EOSP Interface Integration Contract

Status: design reference only. This document does not add or change API behavior.
Purpose: define how the frontend interface should consume backend capabilities and where the UI must show an unavailable state instead of assuming functionality.

## 1. Responsibilities

The backend remains the authority for:
- Authentication and account lifecycle.
- Role-based authorization for learner, instructor and administrator actions.
- User/account administration.
- Curriculum and progress data.
- Bookmarks, assignment submission/review and learning history.
- Assessment delivery and server-side grading.
- Content proposal governance and audit events.

The frontend may adapt navigation and presentation to the signed-in role, but this is never an authorization boundary.

## 2. Interface-to-capability mapping

| Interface area | Backend capability to use | UI behavior |
|---|---|---|
| Sign in / registration | Existing authentication routes | Show request state and validation; do not infer successful sign-in from client state |
| Learner dashboard | Existing user, curriculum and progress APIs | Show only returned data; use explicit empty state if data is absent |
| Learning paths / modules | Existing curriculum routes | Render published curriculum metadata |
| Bookmarks | Bookmark endpoints | Reflect server response; handle conflicts and unavailable records |
| Assignments | Assignment submission endpoints | Show submission state returned by API |
| Instructor review | Assignment review endpoints | Show only authorized submissions and server-confirmed decisions |
| Learning history | History endpoint | Render returned events with stable date formatting |
| Assessments | Assessment delivery/submission endpoints | Do not ship answer keys to the client; display server-graded result |
| Admin overview | Admin metrics endpoint | Do not invent metric values |
| User management | Admin user/role/status endpoints | Enforce server response; confirmation in UI is supplementary |
| Content proposals | Proposal workflow endpoints | Display submitted/reviewed state; approval does not publish content automatically |
| Audit logs | Audit log endpoint | Read-only presentation; no client-side editing |

Exact route paths and response schemas must be taken from the current API implementation/OpenAPI contract during frontend integration. This document intentionally avoids duplicating paths that may change.

## 3. Role-aware experience

- Learner: learner dashboard, curriculum, lessons, assessments, bookmarks, assignments, progress and history.
- Instructor: assigned learner views, assignment review and content proposal workflow.
- Administrator: overview, user management, content governance and audit logs.
- Role changes and account status changes must be reflected only after the API confirms the operation.
- If an API returns forbidden, show an access-denied state and do not retry through a different role or route.

## 4. API state and error presentation

Frontend data views must account for:
- Initial loading.
- Successful response with data.
- Successful response with no records.
- Validation failure.
- Unauthenticated request.
- Forbidden request.
- Missing record.
- Rate limiting or temporary service failure.
- Network/offline failure.

Do not expose stack traces, database details, secrets, internal hostnames or raw exception payloads to end users. Provide a request/correlation identifier only if the API supplies one.

## 5. Security requirements

- Keep server authorization checks on every protected endpoint.
- Never trust role values, user IDs, scores or completion states supplied only by the browser.
- Assessment answer keys remain server-side; grade submissions on the server.
- Validate and normalize all submitted content on the server.
- Record sensitive administrative and governance decisions in the audit trail.
- Use secure transport and the approved session/token storage strategy.
- Apply CSRF protections where cookie-based authentication is used.
- Avoid logging passwords, tokens, assessment answer keys or private learner submissions.
- Do not expose lab execution endpoints or infrastructure until isolated lab controls are independently implemented and reviewed.

## 6. Explicitly unavailable until separately implemented

The interface must not imply these are operational unless the backend and infrastructure are implemented and verified:
- Live isolated lab provisioning/launch/teardown.
- Real-time lab telemetry.
- Production email delivery and account recovery if not configured.
- Live collaboration/chat.
- Certificate issuance or external credential verification.
- Payment/subscription features.
- Public portfolio publishing.
- Advanced analytics beyond existing metrics.

A disabled feature should explain why it is unavailable, not simulate a successful action.

## 7. Integration acceptance criteria

- Each frontend screen maps to an existing API capability or a clearly marked future state.
- Protected requests are rejected correctly for unauthorized roles.
- Client-side navigation restrictions are backed by server-side authorization tests.
- Empty, error and permission states are verified.
- Assessment answer keys are not present in frontend bundles or pre-submission responses.
- Audit-relevant actions are confirmed by backend responses and recorded server-side.
- No backend behavior is changed solely to satisfy a visual placeholder.
