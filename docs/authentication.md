
# SpendWise Authentication & Authorization

## Overview

SpendWise uses JWT bearer access tokens to authenticate API requests.

The authentication system is implemented using:

- FastAPI
- SQLAlchemy 2
- PostgreSQL
- Argon2id password hashing through pwdlib
- PyJWT for signed access tokens
- Pydantic request and response validation

## Registration

Endpoint:

`POST /api/v1/auth/register`

Request:

```json
{
  "email": "user@example.com",
  "password": "A-Strong-Password-2026!"
}
```

Requirements:

- Email addresses must be valid.
- Email addresses are normalized to lowercase.
- Passwords must contain at least 12 characters.
- Passwords are limited to 128 characters.
- Passwords are hashed before database persistence.
- Duplicate email addresses return HTTP 409.

The response contains public user information only.
Password hashes are never returned.

## Login

Endpoint:

`POST /api/v1/auth/login`

Request:

```json
{
  "email": "user@example.com",
  "password": "A-Strong-Password-2026!"
}
```

A successful response contains:

- access_token
- token_type
- expires_in

Invalid credentials return HTTP 401.

The API uses a generic authentication error so callers
cannot distinguish an unknown account from an incorrect password.

## Access tokens

Access tokens are JWTs signed with HS256.

Claims:

- `sub`: User UUID
- `iat`: Token issuance timestamp
- `exp`: Token expiration timestamp
- `type`: Token purpose

Default expiration: 15 minutes.

The signing secret must be stored in the environment and
must never be committed to source control.

## Current user

Endpoint:

`GET /api/v1/auth/me`

Header:

`Authorization: Bearer <access_token>`

The endpoint returns the authenticated user's public account data.

It rejects:

- Missing tokens
- Invalid signatures
- Expired tokens
- Unsupported token types
- Deleted users
- Deactivated users

## Authorization rules

Protected application endpoints must resolve the current user
through `get_current_user`.

The API must never trust a client-supplied user ID as proof
of ownership.

Database queries for user-owned resources must be scoped
to the authenticated user's UUID.

## Password security

Passwords are hashed using Argon2id.

Plaintext passwords must never be:

- Stored in PostgreSQL
- Written to application logs
- Returned by API responses
- Included in exception messages

## Logout and token revocation

The current implementation uses short-lived access tokens
without refresh tokens or server-side revocation.

Logging out means discarding the token in the client session.
An already issued token remains valid until its expiration.

The Next.js BFF will own browser-facing session cookies.
Cookies must use HttpOnly, Secure in production, and an
appropriate SameSite policy.

If immediate token revocation or persistent sessions become
a requirement, introduce database-backed sessions and
refresh-token rotation as a separate security enhancement.

## Backend-for-Frontend architecture

The Next.js application is the browser-facing layer.

The intended production flow is:

Browser -> Next.js BFF -> FastAPI -> PostgreSQL

The browser should not receive the internal FastAPI address
or backend infrastructure credentials.

The BFF should store access tokens in server-managed,
HttpOnly cookies rather than browser-accessible storage.

Cookie-authenticated state-changing requests must have
CSRF protection.

## Operational security

Before production:

- Use HTTPS.
- Generate a unique JWT secret.
- Configure rate limiting on registration and login.
- Avoid logging credentials or access tokens.
- Restrict backend network access.
- Configure secure cookie attributes in the BFF.
- Review password reset and account recovery requirements.
- Monitor repeated failed authentication attempts.
