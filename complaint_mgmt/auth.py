"""
auth.py — Simple password hashing and verification for staff accounts.
Uses hashlib (stdlib) — no extra dependencies.
"""

import hashlib
import secrets


def hash_password(password: str) -> str:
    """Return a salted SHA-256 hash of the password."""
    salt = secrets.token_hex(16)
    hashed = hashlib.sha256((salt + password).encode()).hexdigest()
    return f"{salt}:{hashed}"


def verify_password(password: str, stored_hash: str) -> bool:
    """Verify a plaintext password against the stored salt:hash string."""
    try:
        salt, hashed = stored_hash.split(":", 1)
    except ValueError:
        return False
    return hashlib.sha256((salt + password).encode()).hexdigest() == hashed


def authenticate(username: str, password: str) -> dict | None:
    """
    Return the staff user dict if credentials are valid, else None.
    Avoids circular import by importing database here.
    """
    from database import get_staff_user
    user = get_staff_user(username)
    if user and verify_password(password, user["password_hash"]):
        return dict(user)
    return None
