# MC4 – Automated testing and integration

Member 3: GAYATHRI K

## Objective
Contribute to NFR.2, NFR.3 of ADSS Phase-2 while preserving previous MC work.

## Implementation
Map real endpoints and test accounts. Add tests for remaining matrix items. Run in-process backend tests with `python -m pytest --cov=YOUR_BACKEND --cov-report=term-missing --cov-fail-under=60` after replacing the module name. Skips are not passes. Never commit tokens.

## Run and test
Install `python -m pip install -r source_code/requirements-test.txt`. Run `python -m pytest tests -q` with isolated server settings.

## Status
Starter implementation and local unit-test sources supplied. Integration and acceptance evidence remain pending.

## Suggested commit
`MC4 - Automated testing and integration`
