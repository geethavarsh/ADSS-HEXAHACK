# Acceptance test matrix

| Test | Expected | Status |
|---|---|---|
| Login with test operator and admin | Correct role and session | Pending |
| Operator requests admin-only route | 403 | Pending |
| Invalid input | 400 or 422, service remains available | Pending |
| Exceed configured limit in isolated server | 429 | Pending |
| Admin reads audit log | User, time, action; no secrets | Pending |
| Login → connect → PTT → enhanced audio → transcript → disconnect | Successful integrated flow | Pending |
| Backend coverage | At least 60% of agreed Phase-2 backend/logic | Pending |

The supplied HTTP tests check role access only. Implement the remaining tests against the actual application routes. Use synthetic accounts, not production credentials. Run coverage in the backend process or use in-process FastAPI TestClient; external HTTP tests alone do not measure server coverage.
