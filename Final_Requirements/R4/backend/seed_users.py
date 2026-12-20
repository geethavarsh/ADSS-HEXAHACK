import bcrypt
from getpass import getpass
from database import get_connection, init_db

def create_user(username, role):
    password = getpass(f"Enter password for {username}: ")
    confirm = getpass("Confirm password: ")

    if password != confirm:
        print("Passwords do not match")
        return

    if len(password) < 12 or len(password.encode()) > 72:
        print("Use at least 12 characters and at most 72 bytes")
        return

    password_hash = bcrypt.hashpw(
        password.encode(),
        bcrypt.gensalt()
    ).decode()

    conn = get_connection()

    try:
        conn.execute(
            "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
            (username, password_hash, role)
        )
        conn.commit()
        print(f"{role.upper()} ACCOUNT CREATED")

    except Exception:
        print("Account creation failed or username already exists")

    finally:
        conn.close()

if __name__ == "__main__":
    init_db()
    create_user("admin", "admin")
    create_user("operator", "operator")
