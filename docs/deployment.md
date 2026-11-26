
# SpendWise Deployment

## Production topology

The production Compose stack contains three services:

- PostgreSQL: persistent financial data, not published to the host.
- FastAPI: internal API, not published to the host.
- Next.js: browser-facing application published on port 3000.

The request path is:

`Browser -> Next.js BFF -> FastAPI -> PostgreSQL`

The frontend container reaches FastAPI through the private Docker network.
The browser never receives the internal FastAPI service address.

## Required environment

Create `.env` from `.env.example` and provide unique production values:

- `POSTGRES_DB`
- `POSTGRES_USER`
- `POSTGRES_PASSWORD`
- `JWT_SECRET_KEY`
- `JWT_ALGORITHM=HS256`
- `ACCESS_TOKEN_EXPIRE_MINUTES=15`

Use a long random JWT secret and a unique database password.
Do not reuse development credentials in production.

## Start production stack

```bash
docker compose -f docker-compose.prod.yml build
docker compose -f docker-compose.prod.yml up -d
docker compose -f docker-compose.prod.yml ps
```

The backend container applies Alembic migrations before starting FastAPI.
The frontend is available on port 3000.

## Logs and health

```bash
docker compose -f docker-compose.prod.yml logs -f backend
docker compose -f docker-compose.prod.yml logs -f frontend
docker compose -f docker-compose.prod.yml ps
```

Health endpoints:

- `/api/v1/health/live`
- `/api/v1/health/ready`
- `/api/health` on the frontend

## Backups

Create a logical PostgreSQL backup:

```bash
docker compose -f docker-compose.prod.yml exec -T postgres \
  sh -c 'pg_dump -U "$POSTGRES_USER" "$POSTGRES_DB"' > spendwise-backup.sql
```

Store backups outside the application host and test restoration regularly.
The Compose volume provides persistence, not a backup strategy.

## Reverse proxy and HTTPS

For public deployment, place a maintained reverse proxy or managed ingress
in front of Next.js and terminate TLS there. Configure:

- HTTPS only.
- HSTS after HTTPS is verified.
- Request body limits.
- Authentication endpoint rate limits.
- Trusted forwarded headers.
- Appropriate connection and request timeouts.

Do not publish PostgreSQL or FastAPI directly to the public internet.

## Deployment boundary

This repository provides a production-oriented container topology and CI
workflow. Actual hosting, DNS, TLS certificates, secret management, backup
retention, alerting, and cloud-specific infrastructure still require
environment-specific configuration.
