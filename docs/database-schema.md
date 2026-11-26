# SpendWise — Database Schema Design

## 1. Purpose

This document defines the relational database schema for SpendWise.

It establishes the initial entities, attributes, relationships, constraints, and data integrity requirements before implementing SQLAlchemy models.

The database uses PostgreSQL as its primary relational database.

## 2. Database Conventions

| Convention | Decision |
|---|---|
| Database | PostgreSQL |
| Primary keys | UUID |
| ORM | SQLAlchemy 2.0 |
| Migration tool | Alembic |
| Monetary precision | NUMERIC(12, 2) |
| System timestamps | TIMESTAMPTZ |
| Transaction date | DATE |
| Naming convention | snake_case |
| Default account currency | PKR |
| Financial account model | Single currency per user |

### General Rules

- Every primary key uses UUID.
- Every financial record belongs to a user.
- Monetary values must never use floating-point storage.
- Monetary amounts must be positive.
- System timestamps must use UTC.
- Transaction dates are separate from creation timestamps.
- Financial records must not be accessible across user accounts.
- Database constraints must complement application validation.

## 2.1 SQLAlchemy Model Conventions

All database models inherit from a shared SQLAlchemy declarative base.

### Primary Keys

- UUID primary keys are used across database entities.
- UUID generation uses Python's `uuid.uuid4`.
- PostgreSQL stores identifiers using its native UUID type.

### Timestamps

Models use a shared timestamp mixin.

- `created_at` records the initial creation timestamp.
- `updated_at` records the latest ORM-managed update timestamp.
- Both columns use timezone-aware timestamps.
- PostgreSQL generates initial timestamps using `NOW()`.

### Constraint Naming

All database constraints follow a centralized naming convention.

Examples:

- `pk_users`
- `uq_users_email`
- `fk_transactions_user_id_users`
- `ix_transactions_transaction_date`

### Shared Financial Types

The application uses one shared `FinancialType` enum:

- `income`
- `expense`

Categories and transactions use this common classification to maintain consistent financial semantics.

---

## 3. Entity Definitions

### 3.1 Users

Stores account identity and account-level preferences.

| Column | Type | Constraints |
|---|---|---|
| id | UUID | PRIMARY KEY |
| email | VARCHAR(255) | NOT NULL, UNIQUE |
| password_hash | VARCHAR(255) | NOT NULL |
| currency_code | CHAR(3) | NOT NULL, DEFAULT 'PKR' |
| is_active | BOOLEAN | NOT NULL, DEFAULT TRUE |
| created_at | TIMESTAMPTZ | NOT NULL |
| updated_at | TIMESTAMPTZ | NOT NULL |

Business Rules:

- Email addresses must be normalized before persistence.
- Passwords must be securely hashed.
- Currency code represents the account's financial currency.
- Account currency changes are restricted after financial records exist.
- Deleting a user removes their owned financial records.

### SQLAlchemy Implementation

The User entity is implemented in `app/models/user.py`.

It inherits:

- `UUIDPrimaryKeyMixin` for UUID identifiers.
- `TimestampMixin` for creation and update timestamps.
- The shared SQLAlchemy `Base` declarative class.

Additional database constraints:

- Unique email address.
- Lowercase email storage enforced through a CHECK constraint.
- Required password hash.
- Default currency code of PKR.
- Default active account status.

The model intentionally excludes authentication logic. Password hashing, registration, and login workflows belong to the authentication milestone.

### 3.2 Categories

Stores income and expense classifications.

| Column | Type | Constraints |
|---|---|---|
| id | UUID | PRIMARY KEY |
| user_id | UUID | NOT NULL, FOREIGN KEY |
| name | VARCHAR(100) | NOT NULL |
| type | ENUM | NOT NULL |
| color | VARCHAR(7) | NULL |
| icon | VARCHAR(50) | NULL |
| is_archived | BOOLEAN | NOT NULL, DEFAULT FALSE |
| created_at | TIMESTAMPTZ | NOT NULL |
| updated_at | TIMESTAMPTZ | NOT NULL |

Category Types:

- income
- expense

Constraints:

- A category belongs to exactly one user.
- Category names must be unique per user and category type.
- A category cannot be deleted while referenced by transactions or budgets.
- Archived categories remain available for historical financial records.

Default categories will initially be created as user-owned records.

### 3.3 Transactions

Stores income and expense records.

| Column | Type | Constraints |
|---|---|---|
| id | UUID | PRIMARY KEY |
| user_id | UUID | NOT NULL, FOREIGN KEY |
| category_id | UUID | NOT NULL, FOREIGN KEY |
| amount | NUMERIC(12,2) | NOT NULL, CHECK amount > 0 |
| type | ENUM | NOT NULL |
| description | VARCHAR(255) | NOT NULL |
| payment_method | VARCHAR(30) | NULL |
| transaction_date | DATE | NOT NULL |
| notes | TEXT | NULL |
| created_at | TIMESTAMPTZ | NOT NULL |
| updated_at | TIMESTAMPTZ | NOT NULL |

Transaction Types:

- income
- expense

Business Rules:

- Amounts are always positive.
- Transaction type determines whether the amount represents income or expense.
- The selected category must belong to the transaction's user.
- Category type must match transaction type.
- Historical transaction dates must remain independent of system timestamps.
- Transactions should be indexed by user and transaction date.

### 3.4 Budgets

Stores category-specific monthly spending limits.

| Column | Type | Constraints |
|---|---|---|
| id | UUID | PRIMARY KEY |
| user_id | UUID | NOT NULL, FOREIGN KEY |
| category_id | UUID | NOT NULL, FOREIGN KEY |
| amount | NUMERIC(12,2) | NOT NULL, CHECK amount > 0 |
| month_start | DATE | NOT NULL |
| created_at | TIMESTAMPTZ | NOT NULL |
| updated_at | TIMESTAMPTZ | NOT NULL |

Business Rules:

- A budget belongs to one user.
- A budget must reference a category belonging to the same user.
- Only expense categories can have budgets.
- Budget amounts must be positive.
- month_start must always represent the first day of a month.
- Only one budget can exist per user, category, and month.

Example:

| Month | Category | Budget |
|---|---|---:|
| 2026-11-01 | Food | 20000.00 |
| 2026-11-01 | Transportation | 8000.00 |
| 2026-11-01 | Entertainment | 5000.00 |

---

## 4. Entity Relationship Diagram

```mermaid
erDiagram
    USERS ||--o{ CATEGORIES : owns
    USERS ||--o{ TRANSACTIONS : records
    USERS ||--o{ BUDGETS : creates

    CATEGORIES ||--o{ TRANSACTIONS : classifies
    CATEGORIES ||--o{ BUDGETS : limits

    USERS {
        uuid id PK
        varchar email UK
        varchar password_hash
        char currency_code
        boolean is_active
        timestamptz created_at
        timestamptz updated_at
    }

    CATEGORIES {
        uuid id PK
        uuid user_id FK
        varchar name
        enum type
        varchar color
        varchar icon
        boolean is_archived
        timestamptz created_at
        timestamptz updated_at
    }

    TRANSACTIONS {
        uuid id PK
        uuid user_id FK
        uuid category_id FK
        numeric amount
        enum type
        varchar description
        varchar payment_method
        date transaction_date
        text notes
        timestamptz created_at
        timestamptz updated_at
    }

    BUDGETS {
        uuid id PK
        uuid user_id FK
        uuid category_id FK
        numeric amount
        date month_start
        timestamptz created_at
        timestamptz updated_at
    }
```


## 4. SQLAlchemy Model Implementation

The initial database model layer contains four entities:

- `User`
- `Category`
- `Transaction`
- `Budget`

### 4.1 Shared conventions

All models use:

- UUID primary keys.
- Shared `created_at` and `updated_at` timestamps.
- SQLAlchemy 2 typed mappings.
- Explicit foreign keys and database constraints.
- PostgreSQL-compatible types.

### 4.2 Financial precision

All monetary amounts use `NUMERIC(12, 2)`.

Python application code must use `Decimal` for monetary calculations.
Floating-point values must not be used for financial storage or calculations.

### 4.3 Category ownership

Categories belong to a single user.

The database enforces uniqueness for:

- Category ID and owner ID.
- Owner ID, category name, and financial type.

Categories are archived instead of being deleted when historical
transactions or budgets reference them.

### 4.4 Transaction ownership

Each transaction references:

- Its owning user.
- A category owned by the same user.

A composite foreign key on `(category_id, user_id)` enforces
category ownership at the database level.

The application service must also verify that the transaction
financial type matches the selected category type.

### 4.5 Budget ownership

Each budget references a category owned by the same user.

A unique constraint on `(user_id, category_id, month_start)`
prevents duplicate monthly budgets.

The database requires `month_start` to be the first day of a month.

The application service must reject budgets assigned to income categories.

### 4.6 Deletion behavior

- Deleting a user cascades to their owned records.
- Categories referenced by transactions or budgets cannot be deleted.
- Historical categories should be archived.
- Transaction and budget records retain their category references.

### 4.7 Indexing

Indexes support common access patterns:

- Categories by user and financial type.
- Transactions by user and date.
- Transactions by user, type, and date.
- Transactions by category and date.
- Budgets by user and month.

### 4.8 Migration management

Alembic manages schema changes.

Create a migration:

`alembic revision --autogenerate -m "create initial finance models"`

Review the generated migration before applying it.

Apply migrations with:

`alembic upgrade head`

Never modify an already-applied migration to change an existing schema.
Create a new migration instead.

---

## 5. Relationship Details

### Users → Categories

One user can own multiple categories.

Each category belongs to exactly one user.

### Users → Transactions

One user can record multiple transactions.

Each transaction belongs to exactly one user.

### Users → Budgets

One user can create multiple budgets.

Each budget belongs to exactly one user.

### Categories → Transactions

One category can classify multiple transactions.

Each transaction must reference exactly one category.

### Categories → Budgets

One category can have multiple budgets across different months.

Each budget must reference exactly one category.

---

## 6. Referential Integrity

User ownership must be enforced at the database level.

Transactions and budgets contain both user_id and category_id.

A composite foreign key references the pair (categories.id, categories.user_id).

This ensures a transaction or budget cannot reference another user's category, even if an application-level authorization check is accidentally missed.

Categories must therefore expose a unique constraint on:

- id
- user_id

The composite foreign key must reference these columns in the same order.

### Deletion Strategy

| Relationship | Delete behavior |
|---|---|
| User → Categories | CASCADE |
| User → Transactions | CASCADE |
| User → Budgets | CASCADE |
| Category → Transactions | RESTRICT |
| Category → Budgets | RESTRICT |

Categories referenced by financial records should be archived rather than deleted.

---

## 7. Database Constraints

### Users

- Primary key on id.
- Unique constraint on email.
- Required email and password_hash.
- Required currency_code.

### Categories

- Primary key on id.
- Foreign key on user_id.
- Unique constraint on (user_id, name, type).
- Unique constraint on (id, user_id) to support composite foreign keys.
- Required category type.
- Required category name.

### Transactions

- Primary key on id.
- Foreign key on user_id.
- Composite foreign key on (category_id, user_id).
- CHECK amount > 0.
- Required transaction type.
- Required description.
- Required transaction_date.

### Budgets

- Primary key on id.
- Foreign key on user_id.
- Composite foreign key on (category_id, user_id).
- CHECK amount > 0.
- CHECK month_start represents the first day of a month.
- UNIQUE (user_id, category_id, month_start).

---

## 8. Indexing Strategy

Initial indexes:

| Table | Columns | Reason |
|---|---|---|
| users | email | Account lookup |
| categories | user_id | User category lookup |
| transactions | user_id, transaction_date | User transaction history |
| transactions | user_id, type, transaction_date | Filtered transaction queries |
| transactions | category_id | Category reporting |
| budgets | user_id, month_start | Monthly budget lookup |

Primary key and unique constraints create supporting indexes where appropriate.

Additional indexes will be introduced based on query patterns and actual performance measurements.

---

## 9. Financial Data Rules

### Monetary Precision

Python calculations must use Decimal.

PostgreSQL columns must use NUMERIC(12, 2).

Floating-point values must not be used for monetary calculations.

### Transaction Amounts

Transaction amounts are stored as positive values.

The transaction type determines their meaning.

### Account Currency

The MVP supports one account currency per user.

Transactions and budgets use the account currency.

Currency conversion and multi-currency accounts are future enhancements.

### Date and Time

- transaction_date represents the financial event date.
- created_at represents record creation time.
- updated_at represents the last record modification time.
- System timestamps use UTC.

---

## 10. Application-Level Validation

Some rules require application-level validation in addition to database constraints.

Examples:

1. Transaction type must match category type.
2. Budgets can only reference expense categories.
3. Archived categories cannot be selected for new transactions.
4. Account currency cannot be changed after financial records exist.
5. Email addresses must be normalized before persistence.

Database constraints remain the final protection for data integrity wherever they can express the rule.

---

## 11. Future Considerations

The following entities are intentionally excluded from the initial schema:

- Recurring transactions.
- Financial goals.
- Bank accounts.
- Bank integrations.
- Subscription tracking.
- Currency exchange rates.
- Audit history.
- Notifications.

They will be introduced only when product requirements justify them.

---

## 12. Implementation Sequence

The schema will be implemented in the following order:

1. Define shared SQLAlchemy conventions.
2. Implement shared UUID and timestamp mixins.
3. Define shared financial enums.
4. Implement the User model.
5. Implement the Category model.
6. Implement the Transaction model.
7. Implement the Budget model.
8. Register models with SQLAlchemy metadata.
9. Generate the initial Alembic migration.
10. Review constraints and indexes.
11. Apply migration to PostgreSQL.
12. Verify the resulting database schema.

This document is the source of truth for the initial SpendWise database implementation.
