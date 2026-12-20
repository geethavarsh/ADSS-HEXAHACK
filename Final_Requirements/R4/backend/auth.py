import os
import jwt
import bcrypt
import uuid

from pathlib import Path
from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv
from database import get_connection

load_dotenv(Path(__file__).resolve().parent / ".env")

SECRET_KEY = os.getenv("JWT_SECRET")
ALGORITHM = "HS256"
EXPIRY = int(os.getenv("JWT_EXPIRY_MINUTES", "30"))
ISSUER = "adss-backend"
AUDIENCE = "adss-client"

if not SECRET_KEY or len(SECRET_KEY) < 32:
    raise RuntimeError("JWT secret is missing or too short")


def verify_password(password, password_hash):
    try:
        return bcrypt.checkpw(
            password.encode(),
            password_hash.encode()
        )
    except (ValueError, TypeError):
        return False


def authenticate_user(username, password):
    conn = get_connection()

    try:
        user = conn.execute(
            "SELECT * FROM users WHERE username = ? AND active = 1",
            (username,)
        ).fetchone()

        if user and verify_password(password, user["password_hash"]):
            return {
                "id": user["id"],
                "username": user["username"],
                "role": user["role"]
            }

        return None

    finally:
        conn.close()


def create_token(user):
    session_id = str(uuid.uuid4())
    now = datetime.now(timezone.utc)
    expiry = now + timedelta(minutes=EXPIRY)

    payload = {
        "sub": str(user["id"]),
        "jti": session_id,
        "iat": now,
        "exp": expiry,
        "iss": ISSUER,
        "aud": AUDIENCE
    }

    token = jwt.encode(
        payload, SECRET_KEY, algorithm=ALGORITHM
    )

    conn = get_connection()

    try:
        conn.execute(
            "INSERT INTO sessions (id, user_id, expiry) VALUES (?, ?, ?)",
            (session_id, user["id"], expiry.isoformat())
        )
        conn.commit()
    finally:
        conn.close()

    return token


def validate_token(token):
    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM],
            issuer=ISSUER,
            audience=AUDIENCE,
            options={
                "require": ["sub", "jti", "iat", "exp", "iss", "aud"]
            }
        )

        conn = get_connection()

        try:
            user = conn.execute("""
                SELECT users.id, users.username, users.role,
                       sessions.expiry
                FROM users
                JOIN sessions ON users.id = sessions.user_id
                WHERE sessions.id = ?
                AND users.id = ?
                AND sessions.revoked = 0
                AND users.active = 1
            """, (payload["jti"], payload["sub"])).fetchone()

            if not user:
                return None

            if datetime.fromisoformat(user["expiry"]) <= datetime.now(timezone.utc):
                return None

            return {
                "id": user["id"],
                "username": user["username"],
                "role": user["role"],
                "session_id": payload["jti"]
            }

        finally:
            conn.close()

    except (jwt.InvalidTokenError, ValueError, TypeError):
        return None
