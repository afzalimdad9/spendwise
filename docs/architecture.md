# SpendWise — System Architecture

## 1. Overview

SpendWise is a personal finance and expense intelligence platform.

The application enables users to manage income, expenses, budgets, and financial insights through a centralized interface.

The system follows a modular monolith architecture with clearly separated frontend, backend, application, and database responsibilities.

### Architecture Goals

1. Maintain clear separation of concerns.
2. Keep business logic independent of HTTP request handling.
3. Protect financial data through authentication and authorization.
4. Support reliable financial calculations.
5. Make database schema changes predictable.
6. Allow future scaling without premature microservice complexity.
7. Keep internal backend connectivity out of browser-side code.

---

## 2. High-Level Architecture

```text
                         CLIENT
                           |
                           v
                    Next.js Application
                           |
                   Server-side Requests
                           |
                           v
                    FastAPI Application
                           |
              +------------+------------+
              |            |            |
              v            v            v
          API Layer   Service Layer   Core
              |            |
              +------------+
                           |
                           v
                     Data Access
                           |
                           v
                    SQLAlchemy ORM
                           |
                           v
                      PostgreSQL
```

### Component Responsibilities

| Component | Responsibility |
|---|---|
| Next.js | User interface and server-side backend communication |
| FastAPI | HTTP API and request handling |
| Pydantic | Request validation and response serialization |
| Service Layer | Business rules and financial operations |
| SQLAlchemy | Database access and ORM mapping |
| PostgreSQL | Persistent financial and account data |
| Alembic | Database schema migrations |

---

## 3. Architectural Style

### Modular Monolith

SpendWise uses a modular monolith rather than microservices.

The application is deployed as a cohesive backend while its internal responsibilities are divided into independent modules.

Initial modules:

- Authentication
- Users
- Transactions
- Categories
- Budgets
- Analytics

### Why a Modular Monolith?

A modular monolith provides:

- Simpler development and deployment.
- Easier local debugging.
- Shared database transactions.
- Lower infrastructure overhead.
- Clear boundaries between business domains.
- A practical foundation for future service extraction.

Microservices will only be considered when actual scaling, deployment, or organizational requirements justify them.

---

## 4. Frontend Architecture

### Technology

- Next.js
- React
- TypeScript
- Tailwind CSS

### Responsibilities

The frontend handles:

- User interface rendering.
- Form interactions.
- Client-side input validation.
- Dashboard visualization.
- Transaction management screens.
- Budget management screens.
- Authentication user experience.

### Backend Communication

The browser communicates with Next.js.

Next.js performs server-side requests to FastAPI.

```text
Browser
   |
   v
Next.js
   |
   | Server-side HTTP request
   v
FastAPI
   |
   v
PostgreSQL
```

The browser must not receive:

- Internal backend hostnames.
- Private service credentials.
- Database credentials.
- Server-only environment variables.

### Backend Exposure Strategy

In production, the FastAPI service should be accessible through a private network or an appropriately configured gateway.

The frontend server acts as a Backend-for-Frontend (BFF).

This architecture reduces direct exposure of internal infrastructure.

**Important:** A BFF is not an authorization boundary by itself. FastAPI must independently authenticate requests and enforce access permissions for every protected resource.

---

## 5. Backend Architecture

### Technology

- Python
- FastAPI
- Pydantic
- SQLAlchemy 2.0
- PostgreSQL
- Alembic

### Design Pattern

The backend follows a layered architecture.

```text
                 HTTP Request
                      |
                      v
                  API Router
                      |
                      v
                 Pydantic Schema
                      |
                      v
                 Service Layer
                      |
                      v
                 Data Access
                      |
                      v
                SQLAlchemy ORM
                      |
                      v
                  PostgreSQL
```

### Layer Responsibilities

#### API Layer

Responsible for:

- Defining HTTP endpoints.
- Reading request parameters.
- Applying authentication dependencies.
- Injecting database sessions.
- Calling service functions.
- Returning appropriate HTTP responses.

API routes should remain lightweight.

Business logic should not accumulate inside route handlers.

#### Schema Layer

Responsible for:

- Request validation.
- Response serialization.
- Input constraints.
- Type safety at the API boundary.

Pydantic schemas are separate from SQLAlchemy database models.

#### Service Layer

Responsible for:

- Business rules.
- Transaction operations.
- Budget calculations.
- Financial summaries.
- Application-level validation.
- Coordinating database operations.

The service layer should not depend on FastAPI request objects.

#### Data Access Layer

Responsible for:

- Database queries.
- Persistence operations.
- Reusable query logic.
- SQLAlchemy interactions.

For the initial implementation, SQLAlchemy sessions and ORM queries will be used directly through the service layer. A separate repository abstraction will only be introduced when it provides meaningful value.

#### Core Layer

Responsible for:

- Application configuration.
- Security utilities.
- Authentication configuration.
- Shared application infrastructure.

---

## 6. Backend Directory Structure

```text
backend/
│
├── app/
│   ├── api/
│   │   ├── __init__.py
│   │   └── health.py
│   │
│   ├── core/
│   │   ├── __init__.py
│   │   └── config.py
│   │
│   ├── db/
│   │   ├── __init__.py
│   │   ├── base.py
│   │   ├── dependencies.py
│   │   └── session.py
│   │
│   ├── models/
│   │
│   ├── schemas/
│   │
│   ├── services/
│   │
│   └── main.py
│
├── migrations/
│
├── tests/
│
├── alembic.ini
└── requirements.txt
```

### Directory Responsibilities

| Directory | Purpose |
|---|---|
| `api/` | HTTP routes and endpoint definitions |
| `core/` | Configuration and shared infrastructure |
| `db/` | Database engine, sessions, and dependencies |
| `models/` | SQLAlchemy database models |
| `schemas/` | Pydantic request and response schemas |
| `services/` | Business logic |
| `migrations/` | Alembic migration scripts |
| `tests/` | Automated backend tests |

---

## 7. Database Architecture

### Database Technology

PostgreSQL is the primary relational database.

It is suitable for SpendWise because financial records require:

- Referential integrity.
- Transaction consistency.
- Reliable relational queries.
- Strong indexing capabilities.
- Numeric precision.
- Data isolation.

### Initial Database Entities

The initial database design includes:

1. Users
2. Categories
3. Transactions
4. Budgets

### Entity Relationships

```text
                 USERS
                   |
          +--------+--------+
          |        |        |
          v        v        v
      CATEGORIES TRANSACTIONS BUDGETS
          ^        |
          |        |
          +--------+
```

Conceptually:

- A user owns multiple transactions.
- A user owns multiple categories.
- A user owns multiple budgets.
- A category can be associated with multiple transactions.
- A category can be associated with budget allocations where applicable.

The detailed ERD and constraints will be defined during the database modeling milestone.

### Data Integrity

The database must enforce:

- Primary keys.
- Foreign keys.
- Appropriate uniqueness constraints.
- Required fields.
- Valid relationships.
- Appropriate indexes.
- User ownership relationships.

Application validation and database constraints complement each other; neither replaces the other.

---

## 8. SQLAlchemy Architecture

SQLAlchemy 2.0 is used as the ORM and database interaction layer.

### Engine

The SQLAlchemy Engine manages database connectivity and connection pooling.

The application creates one shared Engine for the process.

Current implementation:

- `pool_pre_ping=True` checks pooled connections before using them.
- SQL logging is enabled in development.
- Database connection settings are loaded from environment configuration.

### Session

A SQLAlchemy Session represents a unit of work with the database.

SpendWise uses a session factory:

```python
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
)
```

Each API request receives its own database session.

### Request-Scoped Database Sessions

FastAPI dependency injection provides database sessions.

Conceptually:

```text
Incoming Request
       |
       v
Create Session
       |
       v
Execute Database Operations
       |
       v
Complete Request
       |
       v
Close Session
```

The dependency closes the session in a `finally` block to ensure cleanup.

Transaction commits and rollbacks must be handled explicitly by the operations responsible for database modifications.

A session must never be shared across concurrent requests.

---

## 9. Database Migration Strategy

Alembic manages database schema evolution.

### Why Alembic?

Manually creating or modifying database tables is difficult to reproduce and audit.

Alembic provides:

- Version-controlled schema changes.
- Repeatable deployments.
- Migration history.
- Upgrade and downgrade operations.
- SQLAlchemy metadata integration.

### Migration Workflow

```text
Modify SQLAlchemy Models
          |
          v
Generate Migration
          |
          v
Review Migration Script
          |
          v
Apply Migration
          |
          v
Updated PostgreSQL Schema
```

Typical commands:

```bash
# Generate a migration
alembic revision --autogenerate -m "add_transaction_model"

# Apply all pending migrations
alembic upgrade head

# View migration history
alembic history

# Check current database revision
alembic current

# Roll back one migration
alembic downgrade -1
```

Autogenerated migrations must be reviewed before application.

Database migrations must be included in version control.

---

## 10. Financial Data Modeling Rules

Financial data requires precision and consistency.

### Monetary Values

Use Python's `Decimal` for monetary calculations.

Use PostgreSQL `NUMERIC(precision, scale)` for monetary columns.

Never use Python floating-point values for financial calculations.

### Transaction Representation

A transaction contains:

- Amount
- Transaction type
- Category
- Description
- Transaction date
- Payment method
- Optional notes
- User ownership

Income and expense are represented using a transaction type rather than negative amounts.

The stored transaction amount remains positive.

### Date and Time Handling

- Transaction dates represent the date of the financial event.
- Creation and update timestamps represent system events.
- System timestamps use UTC.
- Localized dates and times are handled at the presentation layer.

### Example Financial Calculation

Assume a user records:

```text
Monthly Income:       PKR 100,000
Monthly Expenses:    PKR 35,000
--------------------------------
Remaining Balance:   PKR 65,000
Savings Rate:        65%
```

The savings rate is calculated as:

```text
(Income - Expenses) / Income * 100
```

When income is zero, the application must handle the division safely.

---

## 11. Security Architecture

Financial information is sensitive and requires strict access control.

### Authentication

Planned authentication capabilities:

- User registration.
- Login and logout.
- Secure password hashing.
- Authentication token or secure session management.
- Session expiration and revocation.

The authentication mechanism will be finalized during the authentication milestone.

### Authorization

Every protected resource must enforce user ownership.

For example:

A user must not be able to access another user's transaction by changing a transaction ID in an API request.

Authorization must be enforced on the backend, not only in the frontend.

### Password Security

Passwords must never be stored as plain text.

Use an established password hashing algorithm such as Argon2id through a maintained library.

### Environment Configuration

Credentials and secrets must be stored outside source code.

The project uses:

- `.env` for local development.
- `.env.example` for documenting required configuration.
- Environment or secret management services for production.

The `.env` file must never be committed.

### Database Network Security

The PostgreSQL service should not be publicly accessible.

In local development, its port is bound to localhost.

In production, database connectivity should use a private network with restricted access.

### Additional Security Controls

Planned controls include:

- Request validation.
- Rate limiting.
- Secure cookie configuration when cookie-based authentication is used.
- CSRF protection where applicable.
- CORS restrictions.
- SQL injection prevention through parameterized ORM queries.
- Authorization tests.
- Secure error handling.
- Dependency and vulnerability checks.

---

## 12. API Architecture

All application API endpoints use:

```text
/api/v1
```

### Planned API Modules

| Endpoint | Purpose |
|---|---|
| `/api/v1/health` | Application and database health |
| `/api/v1/auth/register` | Register a user |
| `/api/v1/auth/login` | Authenticate a user |
| `/api/v1/auth/logout` | End an authenticated session |
| `/api/v1/transactions` | Manage transactions |
| `/api/v1/categories` | Manage categories |
| `/api/v1/budgets` | Manage budgets |
| `/api/v1/analytics/summary` | Financial summary |
| `/api/v1/analytics/trends` | Financial trends |

The exact request and response contracts will be defined as each module is implemented.

### API Design Principles

- Consistent HTTP methods and status codes.
- Pydantic request and response schemas.
- Pagination for collection endpoints.
- Consistent error responses.
- Explicit authentication requirements.
- User-scoped database queries.
- Versioned endpoints.

---

## 13. Testing Strategy

Testing is required throughout development.

### Unit Tests

Test individual business rules and service functions.

Examples:

- Savings rate calculations.
- Expense totals.
- Budget calculations.
- Transaction validation.

### Integration Tests

Test interactions between application components.

Examples:

- Database connectivity.
- Transaction persistence.
- Category relationships.
- Budget calculations.
- Authentication flows.

### API Tests

Test HTTP endpoints through FastAPI's TestClient.

Examples:

- Valid requests.
- Invalid requests.
- Authentication failures.
- Authorization failures.
- Missing resources.
- Pagination behavior.

### Security Tests

Verify:

- Users cannot access another user's data.
- Unauthenticated users cannot access protected resources.
- Invalid inputs are rejected.
- Sensitive information is not exposed in responses.

---

## 14. Infrastructure and Deployment

### Local Development

Docker Compose manages local PostgreSQL infrastructure.

The frontend and backend run as separate development processes.

### Initial Infrastructure

```text
Developer Machine
       |
       +--------------------+
       |                    |
       v                    v
 Next.js :3000          FastAPI :8000
                            |
                            v
                       PostgreSQL :5432
                       Docker Container
```

### Production Direction

The intended production deployment separates public application access from internal infrastructure.

```text
                    Internet
                       |
                       v
                Reverse Proxy / Gateway
                       |
                       v
                  Next.js Server
                       |
                Private Network
                       |
                       v
                  FastAPI Server
                       |
                Private Database
                       |
                       v
                   PostgreSQL
```

Production deployment will require:

- HTTPS.
- Secure environment configuration.
- Database backups.
- Migration execution strategy.
- Health monitoring.
- Structured logging.
- Error tracking.
- Resource monitoring.
- CI/CD automation.

---

## 15. Scalability Strategy

SpendWise starts as a modular monolith.

Scaling decisions will be driven by actual application requirements.

Potential future improvements:

| Technology | Potential Use |
|---|---|
| Redis | Caching and rate limiting |
| Celery | Background processing |
| Object Storage | Financial report exports |
| PostgreSQL Read Replicas | Read-heavy workloads |
| Observability Platform | Metrics and tracing |

These technologies are not part of the initial MVP unless a concrete requirement justifies their introduction.

---

## 16. Architecture Decision Records

Important architectural decisions should be documented.

| Decision | Choice | Reason |
|---|---|---|
| Backend architecture | Modular monolith | Simpler deployment and clear module boundaries |
| Database | PostgreSQL | Relational integrity and transactional consistency |
| ORM | SQLAlchemy 2.0 | Mature Python database toolkit |
| Migrations | Alembic | Version-controlled schema evolution |
| API framework | FastAPI | Typed APIs and dependency injection |
| Frontend | Next.js | Server-side rendering and BFF capabilities |
| Backend communication | Next.js server-side requests | Keep internal backend connectivity server-side |
| Monetary representation | Decimal / NUMERIC | Financial calculation accuracy |

---

## 17. Current Implementation Status

The architecture is being implemented incrementally.

| Component | Status |
|---|---|
| Repository structure | Initial setup defined |
| FastAPI application | Initial setup defined |
| Next.js application | Initial setup defined |
| PostgreSQL Docker service | Implementation defined |
| SQLAlchemy Engine and Session | Implementation defined |
| Database dependency | Implementation defined |
| Health endpoint | Implementation defined |
| Alembic configuration | Initial setup defined |
| Database models | Pending |
| Authentication | Pending |
| Transaction management | Pending |
| Budget management | Pending |
| Analytics | Pending |
| Production deployment | Pending |

Status should be updated only after implementation and verification.

---

## 18. Future Architecture Evolution

The architecture is intentionally designed to evolve.

Potential future capabilities include:

- Recurring transaction detection.
- Subscription tracking.
- Automated expense categorization.
- Financial anomaly detection.
- Predictive spending analytics.
- Multi-currency support.
- Bank transaction imports.
- Financial goal tracking.

These features will be prioritized after the core financial workflows are reliable.
