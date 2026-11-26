
# SpendWise Security Review

## Implemented controls

- Argon2id password hashing.
- Short-lived signed JWT access tokens.
- Authenticated-user lookup against PostgreSQL.
- Rejection of deleted and deactivated users.
- User ownership derived from the verified token.
- User-scoped queries for financial resources.
- Composite database foreign keys for category ownership.
- Positive, fixed-precision monetary amounts.
- Category type validation for transactions.
- Expense-only budget validation.
- HttpOnly, SameSite=Lax browser session cookie.
- Secure cookie flag in production.
- Same-origin checks for BFF state-changing requests.
- CSV formula-injection mitigation for user-controlled text.
- Backend liveness and readiness endpoints.
- No public port for PostgreSQL or FastAPI in production Compose.

## Operational controls required before public launch

The following require deployment-specific decisions and are not supplied
by an application code change alone:

- HTTPS and HSTS at the reverse proxy or managed ingress.
- Distributed rate limiting for registration and login.
- Secret storage and rotation.
- Database backup retention and restore drills.
- Centralized log retention and alerting.
- Account recovery and password reset workflow.
- A documented process for access-token revocation if immediate logout
  invalidation becomes a business requirement.
- Security review of the selected hosting provider and network boundaries.

## Access token behavior

Access tokens expire after 15 minutes. Logging out clears the browser's
HttpOnly cookie. A copied token remains valid until expiry because this
milestone does not implement a server-side token denylist or refresh-token
rotation.

## Authorization invariant

Every financial query must use the authenticated user's UUID. Client-supplied
user identifiers must never be accepted as authority for data access.
