
# SpendWise Architecture

## Architecture Style

SpendWise follows a modular monolith architecture.

The application consists of two primary applications:

1. Next.js frontend.
2. FastAPI backend.

PostgreSQL will serve as the primary relational database.

## Communication

The frontend communicates with FastAPI through
server-side HTTP requests.

The browser communicates with Next.js rather than
directly accessing the backend API.

## Backend Modules

- api: HTTP routing and endpoint definitions.
- core: Application configuration and security.
- db: Database connections and sessions.
- models: SQLAlchemy database models.
- schemas: Pydantic validation schemas.
- services: Business logic.

## Security Principles

- Passwords must be securely hashed.
- Backend authorization is mandatory.
- Users can access only their own financial data.
- Secrets must never be committed to Git.
