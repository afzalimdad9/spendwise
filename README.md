
# SpendWise

**Understand your money. Control your spending.**

SpendWise is a personal finance and expense intelligence platform designed to help individuals track income, manage expenses, create budgets, and understand their financial habits.

The goal is to turn everyday financial records into useful insights that help people make better financial decisions.

## Problem Statement

Many individuals struggle to understand where their money goes.

Their financial information is often scattered across spreadsheets, banking applications, notes, and manual records. This makes it difficult to:

- Track monthly income and expenses.
- Understand spending patterns.
- Identify unnecessary or recurring expenses.
- Stay within monthly budgets.
- Compare financial performance across months.
- Determine how much money they are actually saving.

SpendWise addresses these problems through a centralized personal finance management platform.

## Core Features

### 1. Authentication and Account Management
- User registration and login.
- Secure password hashing.
- User-specific financial records.
- Profile and account settings.
- Currency preferences.

### 2. Transaction Management
- Record income and expenses.
- Update and delete transactions.
- Categorize financial transactions.
- Track payment methods.
- Filter transactions by date, category, and transaction type.
- Paginated transaction history.

### 3. Categories
- Default income and expense categories.
- Custom categories.
- Category-based spending analysis.

### 4. Budget Management
- Create monthly budgets.
- Set category-specific spending limits.
- Monitor actual spending against allocated budgets.
- Identify budget overruns.
- Track remaining budget.

### 5. Financial Dashboard
- Total income.
- Total expenses.
- Available balance.
- Savings rate.
- Spending breakdown by category.
- Monthly income and expense trends.
- Recent transactions.

### 6. Reports and Analytics
- Monthly financial summaries.
- Category-wise spending reports.
- Historical comparisons.
- Date-based filtering.
- CSV transaction exports.

## User Personas

SpendWise is designed around three primary user personas.

| Persona | Problem | Expected Benefit |
|---|---|---|
| Salaried Professional | Struggles to control monthly expenses | Understand spending and increase savings |
| Freelancer | Has irregular income and multiple clients | Track income and personal/business expenses |
| Student | Has limited monthly funds | Set budgets and avoid overspending |

## Technology Stack

### Frontend
- Next.js
- React
- TypeScript
- Tailwind CSS

### Backend
- Python
- FastAPI
- Pydantic
- SQLAlchemy 2.0

### Database
- PostgreSQL
- Alembic for database migrations

### Infrastructure and Tooling
- Docker
- Docker Compose
- Git
- GitHub Actions
- Pytest

## Architecture Overview

SpendWise follows a modular monolith architecture.

The frontend communicates with the FastAPI backend through Next.js server-side requests. The browser does not directly communicate with the internal backend service.

```text
                    User Browser
                         |
                         v
                  Next.js Frontend
                         |
                  Server-side Requests
                         |
                         v
                    FastAPI API
                         |
                  Application Services
                         |
                         v
                  SQLAlchemy ORM
                         |
                         v
                     PostgreSQL
```

### Architectural Principles

- Separation of frontend and backend responsibilities.
- Modular backend organization.
- Centralized configuration management.
- Database access through SQLAlchemy.
- Schema migrations through Alembic.
- Authentication and user-level data isolation.
- Server-side backend communication.
- Automated testing and maintainable code.

See [docs/architecture.md](docs/architecture.md) for detailed architecture decisions.

## Project Structure

```text
spendwise/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── db/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   └── main.py
│   │
│   ├── migrations/
│   ├── tests/
│   ├── alembic.ini
│   └── requirements.txt
│
├── frontend/
│   └── src/
│       └── app/
│
├── docs/
│   └── architecture.md
│
├── .env.example
├── .gitignore
├── docker-compose.yml
└── README.md
```

## Getting Started

### Prerequisites

Install the following tools:

- Python 3.12+
- Node.js (LTS)
- npm
- Docker
- Docker Compose
- Git

### 1. Clone the Repository

```bash
git clone <repository-url>
cd spendwise
```

### 2. Configure Environment Variables

Create your local environment file:

```bash
cp .env.example .env
```

Update `.env` with your local configuration.

Example:

```env
APP_ENV=development
BACKEND_HOST=0.0.0.0
BACKEND_PORT=8000
FRONTEND_PORT=3000

POSTGRES_DB=spendwise
POSTGRES_USER=spendwise_user
POSTGRES_PASSWORD=change_this_local_password
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
```

**Important:** Never commit `.env` or expose production credentials.

### 3. Start PostgreSQL

From the project root:

```bash
docker compose up -d postgres
```

Verify the container:

```bash
docker compose ps
```

Check PostgreSQL readiness:

```bash
docker exec spendwise-postgres \
  pg_isready -U spendwise_user -d spendwise
```

### 4. Set Up the Backend

Navigate to the backend:

```bash
cd backend
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it:

**Linux/macOS:**

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### 5. Start the Backend

Run the FastAPI development server:

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Available endpoints:

| Resource | URL |
|---|---|
| API Root | http://localhost:8000/ |
| Health Check | http://localhost:8000/api/v1/health |
| Swagger Documentation | http://localhost:8000/docs |
| ReDoc Documentation | http://localhost:8000/redoc |

### 6. Set Up the Frontend

Open another terminal:

```bash
cd ~/Coding/spendwise/frontend
```

Install dependencies:

```bash
npm install
```

Start the development server:

```bash
npm run dev
```

Open:

```text
http://localhost:3000
```

### 7. Run Backend Tests

From the backend directory, with the virtual environment activated:

```bash
pytest -v
```

### 8. Database Migrations

Alembic manages database schema changes.

Check migration history:

```bash
alembic history
```

Check the current database revision:

```bash
alembic current
```

After database models are introduced, generate a migration:

```bash
alembic revision --autogenerate -m "describe_schema_change"
```

Apply migrations:

```bash
alembic upgrade head
```

Review autogenerated migrations before applying them.

## API Design

All application endpoints will use the `/api/v1` prefix.

Planned API modules:

| Module | Responsibility |
|---|---|
| `/api/v1/auth` | Registration, login, logout |
| `/api/v1/transactions` | Transaction management |
| `/api/v1/categories` | Category management |
| `/api/v1/budgets` | Budget management |
| `/api/v1/analytics` | Financial summaries and reports |
| `/api/v1/health` | Application and database health |

## Financial Data Rules

Financial calculations require accuracy.

SpendWise follows these rules:

- Monetary values use decimal-based representations, not floating-point values.
- Database monetary columns use appropriate fixed-precision numeric types.
- Transactions must have positive amounts.
- Income and expenses are distinguished by transaction type.
- Every financial record belongs to a specific user.
- User data must never be accessible across accounts without authorization.
- Transaction dates are handled separately from system timestamps.
- System timestamps should use UTC.

## Security Considerations

Security is a core requirement.

Planned security controls include:

- Secure password hashing.
- Authentication and authorization.
- User-level database access restrictions.
- Request validation through Pydantic.
- Environment-based configuration.
- No committed secrets.
- Restricted database network exposure.
- Rate limiting.
- Secure session and cookie handling where applicable.
- Protection against unauthorized resource access.
- Automated security-focused tests.

The Next.js server-side request layer keeps internal backend connectivity and server credentials out of browser code. It does not replace backend authentication or authorization.

## Authentication

SpendWise provides JWT-based authentication with Argon2id
password hashing.

Available endpoints:

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/v1/auth/register` | Create an account |
| POST | `/api/v1/auth/login` | Authenticate and obtain an access token |
| GET | `/api/v1/auth/me` | Retrieve the authenticated user |

Access tokens expire after 15 minutes by default.

See [Authentication Documentation](docs/authentication.md)
for implementation and security details.

## Development Roadmap

| Milestone | Scope | Status |
|---|---|---|
| 01 | Project foundation and initial setup | Complete |
| 02 | PostgreSQL and SQLAlchemy integration | Complete |
| 03 | Database models and initial migrations | Complete after baseline verification |
| 04 | Authentication and authorization | Complete |
| 05 | Categories, transactions, and budgets | Verified by the automation script |
| 06 | Financial analytics and CSV reporting | Verified by the automation script |
| 07 | Next.js workspace and server-side BFF | Verified by the automation script |
| 08 | Automated tests and application security controls | Verified by the automation script |
| 09 | Containers, CI workflow, and deployment documentation | Configured; GitHub CI and deployment pending |

The build script validates the implementation locally and adds a GitHub Actions
workflow for repeatable backend and frontend checks. Production hosting, DNS,
TLS, secret management, backup retention, and alerting must be configured for
the selected deployment environment.
## Engineering Standards

- Keep business logic separate from API route handlers.
- Use type hints in Python.
- Document non-obvious implementation decisions.
- Write meaningful tests for business-critical functionality.
- Use database migrations instead of manually changing production schemas.
- Follow consistent naming conventions.
- Keep commits small and descriptive.
- Never commit secrets, credentials, or local environment files.

### Commit Convention

This project follows Conventional Commits.

Examples:

```text
feat: add transaction management
fix: prevent duplicate transaction creation
refactor: separate transaction business logic
test: add transaction service tests
docs: update database architecture
chore: configure development environment
```

## License

License: To be determined.
