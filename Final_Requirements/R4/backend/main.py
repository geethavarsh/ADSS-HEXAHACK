import secrets
from fastapi import FastAPI, HTTPException, Request, Response
from pydantic import BaseModel, Field, ConfigDict
from auth import authenticate_user, create_token, validate_token, EXPIRY
from database import get_connection

app = FastAPI(
    title="ADSS Security Backend",
    version="1.0.0"
)

class LoginRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    username: str = Field(min_length=1, max_length=64)
    password: str = Field(min_length=1, max_length=72)


def check_origin(request):
    origin = request.headers.get("origin")
    if origin != "http://127.0.0.1:8000":
        raise HTTPException(403, "Invalid origin")


def get_current_user(request):
    token = request.cookies.get("adss_session")

    if not token:
        raise HTTPException(401, "Authentication required")

    user = validate_token(token)

    if not user:
        raise HTTPException(401, "Invalid or expired session")

    return user


@app.get("/api/health")
def health_check():
    return {"status": "ok"}


@app.post("/api/auth/login")
def login(data: LoginRequest, request: Request, response: Response):
    check_origin(request)

    user = authenticate_user(data.username, data.password)

    if not user:
        raise HTTPException(401, "Invalid credentials")

    token = create_token(user)
    csrf = secrets.token_urlsafe(32)

    response.set_cookie(
        key="adss_session",
        value=token,
        httponly=True,
        samesite="strict",
        secure=False,
        max_age=EXPIRY * 60
    )

    response.set_cookie(
        key="adss_csrf",
        value=csrf,
        samesite="strict",
        secure=False,
        max_age=EXPIRY * 60
    )

    request.state.actor_id = find_actor_id(user["username"])
    return {
        "message": "Login successful",
        "username": user["username"],
        "role": user["role"]
    }


@app.get("/api/auth/me")
def current_user(request: Request):
    user = get_current_user(request)
    request.state.actor_id = find_actor_id(user["username"])

    return {
        "username": user["username"],
        "role": user["role"]
    }


@app.post("/api/auth/logout")
def logout(request: Request, response: Response):
    check_origin(request)
    user = get_current_user(request)
    request.state.actor_id = find_actor_id(user["username"])

    csrf_cookie = request.cookies.get("adss_csrf", "")
    csrf_header = request.headers.get("X-CSRF-Token", "")

    if not csrf_cookie or not secrets.compare_digest(csrf_cookie, csrf_header):
        raise HTTPException(403, "Invalid CSRF token")

    conn = get_connection()

    try:
        conn.execute(
            "UPDATE sessions SET revoked = 1 WHERE id = ?",
            (user["session_id"],)
        )
        conn.commit()
    finally:
        conn.close()

    response.delete_cookie("adss_session")
    response.delete_cookie("adss_csrf")

    return {"message": "Logout successful"}

def require_role(request, *allowed_roles):
    user = get_current_user(request)
    request.state.actor_id = find_actor_id(user["username"])

    if user["role"] not in allowed_roles:
        raise HTTPException(403, "Access denied")

    return user


@app.get("/api/audit")
def view_audit(
    request: Request,
    limit: int = 50,
    offset: int = 0
):
    require_role(request, "admin")

    if not 1 <= limit <= 100 or offset < 0:
        raise HTTPException(422, "Invalid pagination")

    conn = get_connection()

    try:
        rows = conn.execute("""
            SELECT id, timestamp, actor_id, action, outcome
            FROM audit
            ORDER BY id DESC
            LIMIT ? OFFSET ?
        """, (limit, offset)).fetchall()

        return {"logs": [dict(row) for row in rows]}

    finally:
        conn.close()


@app.get("/api/metrics")
def view_metrics(request: Request):
    require_role(request, "admin", "operator")

    raise HTTPException(503, "ML adapter not connected")

from collections import defaultdict, deque
from time import monotonic
from fastapi.responses import JSONResponse

login_attempts = defaultdict(deque)

@app.middleware("http")
async def login_rate_limit(request, call_next):
    if request.method == "POST" and request.url.path == "/api/auth/login":
        ip = request.client.host
        now = monotonic()
        attempts = login_attempts[ip]

        while attempts and now - attempts[0] >= 60:
            attempts.popleft()

        if len(attempts) >= 5:
            return JSONResponse(
                status_code=429,
                content={"detail": "Too many requests. Try again later."}
            )

        attempts.append(now)

    return await call_next(request)


from database import record_audit, find_actor_id

@app.middleware("http")
async def audit_middleware(request, call_next):
    response = await call_next(request)

    path = request.url.path
    status = response.status_code
    action = None
    outcome = None

    if path == "/api/auth/login" and request.method == "POST":
        action = "LOGIN"

        if status == 200:
            outcome = "SUCCESS"
        elif status == 401:
            outcome = "FAILED"
        elif status == 429:
            outcome = "RATE_LIMITED"
        elif status == 422:
            outcome = "INVALID_INPUT"
        elif status == 403:
            outcome = "DENIED"

    elif status == 403 and path.startswith("/api/"):
        action = "ACCESS"
        outcome = "DENIED"

    elif path == "/api/auth/logout" and request.method == "POST":
        if 200 <= status < 300:
            action = "LOGOUT"
            outcome = "SUCCESS"

    if action and outcome:
        record_audit(getattr(request.state, "actor_id", None), action, outcome, path)

    return response


from pydantic import StrictBool

class PTTRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    active: StrictBool

class BypassRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    enabled: StrictBool

def verify_control_access(request):
    check_origin(request)
    user = require_role(request, "admin", "operator")

    csrf_cookie = request.cookies.get("adss_csrf", "")
    csrf_header = request.headers.get("X-CSRF-Token", "")

    if not csrf_cookie or not secrets.compare_digest(csrf_cookie, csrf_header):
        raise HTTPException(403, "Invalid CSRF token")

    return user
@app.post("/api/ptt")
def control_ptt(data: PTTRequest, request: Request):
    user = verify_control_access(request)
    
    check_control_rate_limit(user, release=not data.active)
    record_audit(find_actor_id(user["username"]), "PTT", "UNAVAILABLE")
    raise HTTPException(503, "PTT adapter not connected")
@app.post("/api/bypass")
def control_bypass(data: BypassRequest, request: Request):
    user = verify_control_access(request)
    check_control_rate_limit(user)
    record_audit(find_actor_id(user["username"]), "BYPASS", "UNAVAILABLE")
    raise HTTPException(503, "Bypass adapter not connected")


api_read_attempts = defaultdict(deque)

@app.middleware("http")
async def read_api_rate_limit(request, call_next):
    path = request.url.path

    if request.method == "GET" and path.startswith("/api/"):
        try:
            user = get_current_user(request)
        except HTTPException:
            return await call_next(request)

        username = user["username"]
        now = monotonic()
        attempts = api_read_attempts[username]

        while attempts and now - attempts[0] >= 60:
            attempts.popleft()

        if len(attempts) >= 120:
            return JSONResponse(
                status_code=429,
                content={"detail": "API rate limit exceeded"},
                headers={"Retry-After": "60"}
            )

        attempts.append(now)

    return await call_next(request)


from threading import Lock

control_attempts = defaultdict(deque)
control_lock = Lock()

def check_control_rate_limit(user, release=False):
    if release:
        return

    username = user["username"]

    with control_lock:
        now = monotonic()
        attempts = control_attempts[username]

        while attempts and now - attempts[0] >= 60:
            attempts.popleft()

        if len(attempts) >= 60:
            raise HTTPException(
                status_code=429,
                detail="Control rate limit exceeded",
                headers={"Retry-After": "60"}
            )

        attempts.append(now)


import asyncio
from fastapi import WebSocket, WebSocketDisconnect

@app.websocket("/ws/live")
async def live_websocket(websocket: WebSocket):
    try:
        check_origin(websocket)
        user = get_current_user(websocket)

        if user["role"] not in ("admin", "operator"):
            raise HTTPException(403, "Access denied")

    except HTTPException:
        await websocket.close(code=1008)
        return

    await websocket.accept()

    try:
        while True:
            user = get_current_user(websocket)

            if user["role"] not in ("admin", "operator"):
                await websocket.close(code=1008)
                return

            await websocket.send_json({
                "type": "status",
                "status": "connected",
                "role": user["role"],
                "metrics": None,
                "transcript": None,
                "adapter_connected": False
            })

            await asyncio.sleep(2)

    except HTTPException:
        await websocket.close(code=1008)

    except WebSocketDisconnect:
        pass

