#!/usr/bin/env python3
"""
Quick script to check database status
"""
from app import create_app
from sqlalchemy import inspect, text

app = create_app()

with app.app_context():
    from app import db, Product, User
    
    print("=" * 60)
    print("DATABASE STATUS CHECK")
    print("=" * 60)
    
    # Check products table structure
    print("\n1. PRODUCTS TABLE STRUCTURE:")
    inspector = inspect(db.engine)
    columns = inspector.get_columns('products')
    for col in columns:
        name = col.get('name') or col.get('column_name')
        col_type = col.get('type')
        nullable = col.get('nullable', 'Unknown')
        default = col.get('default', 'None')
        print(f"   - {name}: {col_type}, Nullable={nullable}, Default={default}")
    
    # Check if approved column allows NULL
    print("\n2. APPROVED COLUMN CHECK:")
    approved_col = next((c for c in columns if (c.get('name') or c.get('column_name')) == 'approved'), None)
    if approved_col:
        if approved_col.get('nullable'):
            print("   ✅ 'approved' column ALLOWS NULL (correct)")
        else:
            print("   ❌ 'approved' column DOES NOT ALLOW NULL (needs fix)")
            print("   Run: ALTER TABLE products MODIFY COLUMN approved TINYINT(1) NULL DEFAULT NULL;")
    else:
        print("   ❌ 'approved' column NOT FOUND")
    
    # Check images_json column
    print("\n3. IMAGES_JSON COLUMN CHECK:")
    images_col = next((c for c in columns if (c.get('name') or c.get('column_name')) == 'images_json'), None)
    if images_col:
        print(f"   ✅ 'images_json' column EXISTS")
    else:
        print(f"   ❌ 'images_json' column NOT FOUND (will be added on next server start)")
    
    # Count products
    print("\n4. PRODUCTS COUNT:")
    total_products = Product.query.count()
    pending_products = Product.query.filter(Product.approved.is_(None)).count()
    approved_products = Product.query.filter_by(approved=True).count()
    rejected_products = Product.query.filter_by(approved=False).count()
    
    print(f"   Total products: {total_products}")
    print(f"   Pending: {pending_products}")
    print(f"   Approved: {approved_products}")
    print(f"   Rejected: {rejected_products}")
    
    # Show recent products
    print("\n5. RECENT PRODUCTS:")
    recent = Product.query.order_by(Product.id.desc()).limit(5).all()
    if recent:
        for p in recent:
            print(f"   - ID {p.id}: {p.name} by {p.owner.email} (approved={p.approved})")
    else:
        print("   No products found in database")
    
    # Count users
    print("\n6. USERS COUNT:")
    total_users = User.query.count()
    print(f"   Total users: {total_users}")
    
    print("\n" + "=" * 60)
    print("CHECK COMPLETE")
    print("=" * 60)
