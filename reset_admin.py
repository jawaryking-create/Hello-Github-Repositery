"""Create or reset the single bootstrap administrator account safely."""
from getpass import getpass
from sqlalchemy import text
from werkzeug.security import generate_password_hash
from backend.python.server import engine

email = input("Administrator email: ").strip().lower()
password = getpass("New administrator password (12+ characters): ")
confirm = getpass("Confirm password: ")
if "@" not in email or len(email) > 254:
    raise SystemExit("Enter a valid email address.")
if len(password) < 12:
    raise SystemExit("Password must be at least 12 characters.")
if password != confirm:
    raise SystemExit("Passwords do not match.")

with engine.begin() as connection:
    existing = connection.execute(
        text("SELECT id FROM users WHERE email = :email"), {"email": email}
    ).first()
    values = {"email": email, "password_hash": generate_password_hash(password)}
    if existing:
        connection.execute(
            text("UPDATE users SET password_hash = :password_hash, is_admin = TRUE WHERE email = :email"),
            values,
        )
        print("Administrator account password updated.")
    else:
        connection.execute(
            text("INSERT INTO users(email, password_hash, is_admin) VALUES(:email, :password_hash, TRUE)"),
            values,
        )
        print("Administrator account created.")
print("Done. Keep your credentials private.")
