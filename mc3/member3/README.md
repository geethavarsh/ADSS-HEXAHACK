# Member 3: Authentication and encryption

Status: starter implementation; integration and actual measurements pending. AI-assisted draft; review against event rules.

## Steps
1. Install fastapi uvicorn bcrypt PyJWT cryptography python-dotenv.
2. Generate JWT secret using `python -c "import secrets; print(secrets.token_hex(32))"`. Generate bcrypt hashes locally with bcrypt.hashpw and getpass. Set environment variables or local .env; never commit them.
3. Run `uvicorn auth:app --env-file .env --host 127.0.0.1`. Test /docs with both roles and confirm operator /admin returns 403.
4. Test AES-GCM round trip and modified ciphertext rejection. Share test key privately with Member 2.
5. Integrate Member 5 rate limits and audit. Prototype lacks replay protection, key exchange and authenticated voice-session binding; do not expose publicly.

## Commit after each real step
1. `git add mc3/member3` then `git commit -m "Add authentication and AES-GCM prototype"` after reviewing code.
2. Run the listed tests and save actual evidence; commit evidence separately.
3. Push your own branch and request merge. Do not commit credentials or private audio.

## Mentor explanation
Explain the input, output, dependency, actual test result and remaining limitation. Never claim a target passed without evidence.
