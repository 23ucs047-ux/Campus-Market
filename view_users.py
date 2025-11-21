#!/usr/bin/env python3
"""
View users from the configured database (SQLite/MySQL) via SQLAlchemy.
"""
from contextlib import contextmanager
from app import create_app, db  # type: ignore


@contextmanager
def app_context():
    app = create_app()
    with app.app_context():
        yield app


def view_users():
    with app_context() as app:
        User = app.User  # type: ignore[attr-defined]

        users = db.session.query(User).order_by(User.id.asc()).all()
        if not users:
            print("No users found in database.")
            return

        print("=" * 80)
        print("CAMPUS MARKET - STORED USERS")
        print("=" * 80)

        for user in users:
            print(f"ID: {user.id}")
            print(f"Name: {user.full_name}")
            print(f"Department: {user.department}")
            print(f"Email: {user.email}")
            print(f"Password Hash: {str(user.password_hash)[:20]}...")
            print(f"Created: {user.created_at}")
            print("-" * 40)

        print(f"\nTotal users: {len(users)}")


if __name__ == "__main__":
    view_users()
