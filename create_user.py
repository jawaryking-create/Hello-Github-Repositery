from getpass import getpass
from sqlalchemy import text
from werkzeug.security import generate_password_hash

from backend.python.server import engine

print("IComeToPEH - Create a student account")
email = input("Email address: ").strip().lower()
password = getpass("New password (minimum 12 characters): ")
confirm = getpass("Confirm password: ")

if "@" not in email or len(email) > 254:
    raise SystemExit("Please enter a valid email address.")
if len(password) < 12:
    raise SystemExit("Password must be at least 12 characters.")
if password != confirm:
    raise SystemExit("Passwords do not match.")

try:
    with engine.begin() as con:
        con.execute(text("INSERT INTO users (email, password_hash, is_admin) VALUES (:email, :password_hash, :is_admin)"), {
            "email": email,
            "password_hash": generate_password_hash(password),
            "is_admin": False,
        })
    print("Student account created. Keep the password private.")
except Exception as exc:
    print("Could not create account. It may already exist or the database may be unavailable.")
    print(type(exc).__name__)
