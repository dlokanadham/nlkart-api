---
name: add-api-endpoint
description: Scaffold a new Flask-RESTX API endpoint with model, route, auth, and Swagger docs
argument-hint: <endpoint-name> <description>
user-invocable: true
allowed-tools: Read, Write, Edit, Bash, Glob, Grep
---

# Add API Endpoint

Create a new API endpoint called `$ARGUMENTS` following nlkart-api conventions.

## Steps

1. **Ask** for endpoint name (if not provided), which roles can access it, and what CRUD operations are needed.

2. **Create Model** — `app/models/$0.py`
   - SQLAlchemy declarative model
   - INT IDENTITY(1,1) primary key
   - `to_dict()` method returning camelCase keys
   - `CreatedAt` column with `default=func.now()`

3. **Create Route** — `app/routes/$0.py`
   - Flask-RESTX Namespace with Swagger models
   - Resource classes for list (GET/POST) and detail (GET/PUT/DELETE)
   - `@role_required('RoleName')` decorator on protected routes
   - Use `get_db()` for database sessions (always close in finally block)
   - Return plain dicts — NEVER use `jsonify()`

4. **Register Namespace** — `app/__init__.py`
   - Import the namespace
   - Add: `api.add_namespace(ns, path='/api/$0')`

5. **Create Tests** — `tests/test_$0.py`
   - Use MockSession pattern from conftest
   - Patch `get_db` in the new route module
   - Test CRUD operations with `admin_auth` and `user_auth` fixtures
   - Name tests as `test_<action>_<scenario>`

6. **Verify** — Run `python -m pytest tests/test_$0.py -v` to confirm tests pass.
