# nlkart-api — Flask REST API

## Overview
Backend API for the nlkart e-commerce platform. Provides RESTful endpoints with Swagger documentation.

## Tech Stack
- Python 3.11, Flask, Flask-RESTX (auto-generates Swagger at /swagger)
- SQLAlchemy ORM with pyodbc (SQL Server via ODBC Driver 17)
- bcrypt for password hashing
- Basic Auth (username:password in Authorization header)

## Database
- SQL Server on localhost, Windows Authentication
- Database name: `nlkart_db`
- Connection: `DRIVER={ODBC Driver 17 for SQL Server};SERVER=localhost;DATABASE=nlkart_db;Trusted_Connection=yes`

## File Structure Rules
- Routes (endpoints): `app/routes/<name>.py` — each file is a Flask-RESTX Namespace
- Models (ORM): `app/models/<name>.py` — SQLAlchemy declarative models
- Auth middleware: `app/middleware/auth.py` — `@auth_required` and `@role_required('RoleName')`
- App factory: `app/__init__.py` — register all namespaces here
- Config: `app/config.py`
- Tests: `tests/test_<name>.py`

## Adding a New Endpoint (Step-by-step)
1. Create `app/routes/<name>.py` with Flask-RESTX Namespace
2. Create `app/models/<name>.py` with SQLAlchemy model (if new table)
3. Use `@role_required('RoleName')` decorator for protected routes
4. Register namespace in `app/__init__.py`: `api.add_namespace(ns, path='/api/<name>')`
5. Add tests in `tests/test_<name>.py` using MockSession pattern

## Conventions
- Model `to_dict()` methods return camelCase keys (e.g., `userId`, `roleName`, `productId`)
- Use `get_db()` from `app.database` for DB sessions (always close in finally block)
- Role names: Administrator, Dealer, Reviewer, EndUser, SupportAgent
- Port: 8007

## Do's and Don'ts
- ALWAYS return plain dicts from endpoints — NEVER use `jsonify()` (breaks Flask-RESTX serialization)
- ALWAYS use `@role_required('RoleName')` — NEVER use `@login_required` (doesn't exist here)
- ALWAYS register new namespaces in `app/__init__.py`
- NEVER import `get_db` from `app.database` in tests — patch it in the module that imports it

## Testing
- Run: `python -m pytest tests/ -v` (60 tests, 7 files)
- All tests use mocked DB (MockSession) — no SQL Server needed
- See `.claude/rules/testing.md` for detailed test conventions

## Dependency: nlkart-database (SQL Schema)
- 11 tables: Roles, Users, Categories, Products, CartItems, Orders, OrderItems, ProductReviews, Transactions, Notifications, OfferRules
- All PKs are INT IDENTITY(1,1)
- DB column names: PascalCase (UserId, RoleName, ProductId)
- API returns camelCase via to_dict() (userId, roleName, productId)

## Related Repos
- nlkart (React frontend — consumes this API): `../nlkart`
- nlkart-database (SQL schema this API reads/writes): `../nlkart-database`
- nlkart-utils (utility scripts triggered via /admin/utils/ endpoints): `../nlkart-utils`
