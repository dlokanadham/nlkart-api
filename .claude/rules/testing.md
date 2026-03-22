---
description: Testing conventions for nlkart-api Python tests
globs: tests/**/*.py
---

# Testing Rules for nlkart-api

## Test Framework
- pytest with no plugins needed
- Run: `python -m pytest tests/ -v`

## MockSession Pattern
All tests use `MockSession` from `conftest.py` — NEVER connect to real database.

The conftest provides:
- `mock_db` fixture — a MockSession that simulates DB queries
- `client` fixture — Flask test client with mocked DB
- `admin_auth` / `user_auth` fixtures — pre-built auth headers
- `_reset_shared_objects` autouse fixture — prevents test mutation leakage

## Critical Rule: Patching get_db
When mocking the database, you must patch `get_db` in ALL 12 modules that import it, not just in `app.database`:
- app.routes.auth, app.routes.products, app.routes.cart, app.routes.orders
- app.routes.dealer, app.routes.approval, app.routes.reviews, app.routes.users
- app.routes.wallet, app.routes.notifications, app.routes.admin_utils
- app.middleware.auth

## Test File Naming
- File: `tests/test_<module_name>.py`
- Functions: `test_<action>_<scenario>` (e.g., `test_login_success`, `test_add_to_cart_invalid_product`)

## Fake Objects
Use fresh factory functions from conftest (e.g., `fresh_users()`, `fresh_products()`) — NEVER modify shared test data directly.

## What NOT to do
- NEVER use `jsonify()` in expected responses — endpoints return plain dicts
- NEVER skip patching a module — missing patches cause "real DB" connection attempts
- NEVER share mutable state between tests — use the autouse reset fixture
