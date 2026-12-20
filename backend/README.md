\# ADSS – R4 Security Backend



\## Overview



The security backend provides authentication, role-based access control, API protection and activity monitoring for the ADSS communication system.



\## Technologies Used



\- Python

\- FastAPI

\- Uvicorn

\- SQLite

\- bcrypt

\- JWT

\- Pydantic

\- WebSocket



\## Implemented Features



\- Admin and operator authentication

\- Secure password hashing using bcrypt

\- JWT-based session authentication

\- Role-Based Access Control (RBAC)

\- Input validation

\- API rate limiting

\- CSRF and origin validation

\- Environment-based secret management

\- Audit log recording with user ID and timestamp

\- Protected WebSocket communication

\- Protected PTT and bypass API endpoints

\- Session logout



\## Security Testing Results



| Test | Result |

|---|---|

| Backend health check | 200 – Passed |

| Valid login | 200 – Passed |

| Invalid credentials | 401 – Passed |

| Unauthorized access | 401 – Passed |

| Restricted role access | 403 – Passed |

| Invalid CSRF token | 403 – Passed |

| Invalid input | 422 – Passed |

| Rate limiting | 429 – Passed |

| Audit log retrieval | 200 – Passed |

| Logout verification | Passed |

| WebSocket authentication | Passed |

| WebSocket origin validation | Passed |



\## Role Permissions



\### Admin



\- Secure login and logout

\- Access to audit logs

\- Access to communication control endpoints

\- Access to metrics and live status endpoints



\### Operator



\- Secure login and logout

\- Access to communication control endpoints

\- Access to metrics and live status endpoints

\- Restricted from administrative audit logs



\## Installation



```powershell

python -m venv .venv

.\\.venv\\Scripts\\Activate.ps1

pip install -r requirements.txt

```



Configure the required environment variables locally and initialize the admin and operator accounts using `seed\_users.py`.



\## Run the Backend



```powershell

python -m uvicorn main:app --host 127.0.0.1 --port 8000

```



Swagger API documentation:



http://127.0.0.1:8000/docs



\## Security Practices



Passwords are hashed before database storage. Environment files, local databases and virtual environments are excluded from Git tracking.



\## Integration Status



The security backend has been implemented, manually tested and merged into the main branch.



PTT, bypass and metrics endpoints are protected but require connection to the actual audio and ML processing adapters. WebSocket authentication is operational, while live metrics and transcription integration remain pending.



\## Conclusion



The backend establishes a protected foundation for the ADSS communication system through authentication, access control, request validation and audit monitoring.

