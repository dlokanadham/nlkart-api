---
name: run-tests
description: Run all Python API tests and report results
user-invocable: true
allowed-tools: Bash, Read
---

# Run Tests

Run all nlkart-api Python tests and report results.

## Steps

1. **Run** all tests:
   ```
   python -m pytest tests/ -v
   ```

2. **Parse** output for pass/fail counts.

3. **If all pass** — report total count and time taken.

4. **If failures** — for each failed test:
   - Show the test name and file
   - Show the assertion error or exception
   - Suggest a likely fix based on common patterns:
     - Missing `get_db` patch → add patch for the new module
     - `jsonify` error → replace with plain dict return
     - Auth error → check `@role_required` decorator
     - Import error → check `app/__init__.py` namespace registration
