#!/usr/bin/env python3
"""
Simple script to view products stored in the configured database
(uses the same SQLAlchemy models as the app). Avoids printing large image blobs.
"""
from contextlib import contextmanager
from app import create_app, db  # type: ignore


@contextmanager
def app_context():
    app = create_app()
    with app.app_context():
        yield app


def view_products():
    with app_context() as app:
        Product = app.Product  # type: ignore[attr-defined]
        User = app.User  # type: ignore[attr-defined]

        rows = (
            db.session.query(Product, User)
            .join(User, User.id == Product.owner_id)
            .order_by(Product.id.desc())
            .all()
        )

        if not rows:
            print("No products found in database.")
            return

        print("=" * 100)
        print("CAMPUS MARKET - STORED PRODUCTS")
        print("=" * 100)

        for product, owner in rows:
            print(f"ID: {product.id}")
            print(f"Name: {product.name}")
            print(f"Price: {product.price}")
            print(f"Owner: {owner.email}")
            print(f"Contact: {product.contact_number}")
            print(f"Approved: {bool(product.approved)}")
            print(f"Created: {product.created_at}")
            # Do not print image_base64 to keep output readable
            desc_preview = (product.description or "").strip()
            if len(desc_preview) > 120:
                desc_preview = desc_preview[:117] + "..."
            print(f"Description: {desc_preview}")
            print("-" * 60)

        print(f"\nTotal products: {len(rows)}")


if __name__ == "__main__":
    view_products()


