# Implementation and handover

## Design
Map real endpoints and test accounts. Add tests for remaining matrix items. Run in-process backend tests with `python -m pytest --cov=YOUR_BACKEND --cov-report=term-missing --cov-fail-under=60` after replacing the module name. Skips are not passes. Never commit tokens.

## Integration procedure
1. Review the existing application and identify the actual integration point.
2. Copy source files into the appropriate application module without overwriting existing work.
3. Run the local tests and connect to the real application.
4. Record actual acceptance evidence and explain the changes to the mentor.

## Verification
Install `python -m pip install -r source_code/requirements-test.txt`. Run `python -m pytest tests -q` with isolated server settings.

## Limitations
No full application integration or field-device validation has been performed in this package.
