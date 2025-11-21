from datetime import datetime, timedelta
import os
import re
import secrets
import random
import smtplib
from email.mime.text import MIMEText
from dotenv import load_dotenv  # type: ignore

from flask import Flask, jsonify, request, send_from_directory, session
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash


load_dotenv()

db = SQLAlchemy()


def create_app() -> Flask:
    app = Flask(
        __name__,
        static_folder=".",  # serve current directory so existing HTML can be opened via Flask
        static_url_path=""
    )

    # Database config: MySQL ONLY
    def build_database_uri() -> str:
        # Highest priority: explicit DATABASE_URL (must be MySQL)
        database_url = os.environ.get("DATABASE_URL")
        if database_url:
            if not database_url.lower().startswith("mysql+") and not database_url.lower().startswith("mysql://"):
                raise RuntimeError("DATABASE_URL must be a MySQL URL (e.g., mysql+pymysql://...)")
            return database_url

        # Otherwise construct from MySQL env vars
        mysql_host = os.environ.get("MYSQL_HOST")
        mysql_db = os.environ.get("MYSQL_DB")
        mysql_user = os.environ.get("MYSQL_USER")
        mysql_password = os.environ.get("MYSQL_PASSWORD")
        mysql_port = os.environ.get("MYSQL_PORT", "3306")

        if all([mysql_host, mysql_db, mysql_user, mysql_password]):
            return (
                f"mysql+pymysql://{mysql_user}:{mysql_password}@{mysql_host}:{mysql_port}/{mysql_db}?charset=utf8mb4"
            )

        # Developer-friendly default for local XAMPP if nothing is configured
        # This assumes: host=127.0.0.1, port=3306, user=root, empty password, db=campus_market
        # If this doesn't match your local setup, set DATABASE_URL or MYSQL_* env vars.
        default_url = "mysql+pymysql://root:@127.0.0.1:3306/campus_market?charset=utf8mb4"
        print(
            "[WARN] DATABASE_URL/MYSQL_* not set. Falling back to local MySQL default:"
            f" {default_url}\n"
            "       Set DATABASE_URL or MYSQL_HOST/MYSQL_DB/MYSQL_USER/MYSQL_PASSWORD to override."
        )
        return default_url

    app.config["SQLALCHEMY_DATABASE_URI"] = build_database_uri()
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", secrets.token_hex(32))
    app.config["MAX_CONTENT_LENGTH"] = 50 * 1024 * 1024  # 50MB max request size
    
    # Enable CORS for local development with credentials support
    CORS(app, supports_credentials=True, origins=["http://localhost:5000", "http://127.0.0.1:5000"])

    # Global error handler for JSON errors
    @app.errorhandler(413)
    def request_entity_too_large(error):
        return jsonify({"ok": False, "error": "Request too large. Please use smaller images."}), 413
    
    @app.errorhandler(400)
    def bad_request(error):
        return jsonify({"ok": False, "error": "Bad request. Please check your data."}), 400

    db.init_app(app)

    # Models
    class User(db.Model):  # type: ignore[valid-type]
        __tablename__ = "users"

        id = db.Column(db.Integer, primary_key=True)
        full_name = db.Column(db.String(120), nullable=False)
        department = db.Column(db.String(120), nullable=False)
        email = db.Column(db.String(255), unique=True, nullable=False, index=True)
        password_hash = db.Column(db.String(255), nullable=False)
        created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

        def to_safe_dict(self) -> dict:
            return {
                "id": self.id,
                "name": self.full_name,
                "department": self.department,
                "email": self.email,
                "createdAt": self.created_at.isoformat(),
            }

    # Store on app for type access in routes
    app.User = User  # type: ignore[attr-defined]

    class Product(db.Model):  # type: ignore[valid-type]
        __tablename__ = "products"

        id = db.Column(db.Integer, primary_key=True)
        name = db.Column(db.String(200), nullable=False)
        price = db.Column(db.String(50), nullable=False)
        description = db.Column(db.Text, nullable=False)
        contact_number = db.Column(db.String(50), nullable=False)
        image_base64 = db.Column(db.Text, nullable=False)  # Legacy: kept for backward compatibility
        images_json = db.Column(db.Text, nullable=True)  # New: JSON array of images
        owner_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
        created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
        approved = db.Column(db.Boolean, nullable=True, default=None, server_default=None)
        sold = db.Column(db.Boolean, nullable=False, default=False)
        sold_at = db.Column(db.DateTime, nullable=True)

        owner = db.relationship(User, backref=db.backref("products", lazy=True))

        def to_dict(self) -> dict:
            import json
            # Support both old single image and new multiple images
            images = []
            if self.images_json:
                try:
                    images = json.loads(self.images_json)
                except:
                    images = [self.image_base64] if self.image_base64 else []
            elif self.image_base64:
                images = [self.image_base64]
            
            return {
                "id": self.id,
                "name": self.name,
                "price": self.price,
                "desc": self.description,
                "contact": self.contact_number,
                "img": images[0] if images else "",  # First image for backward compatibility
                "images": images,  # All images
                "owner": self.owner.email,
                "createdAt": self.created_at.isoformat(),
                "approved": self.approved,  # None for pending, True for approved, False for rejected
                "sold": self.sold,
                "soldAt": self.sold_at.isoformat() if self.sold_at else None,
            }

    app.Product = Product  # type: ignore[attr-defined]

    class Wishlist(db.Model):  # type: ignore[valid-type]
        __tablename__ = "wishlists"

        id = db.Column(db.Integer, primary_key=True)
        user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
        product_id = db.Column(db.Integer, db.ForeignKey("products.id"), nullable=False, index=True)
        created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

        user = db.relationship(User, backref=db.backref("wishlist", lazy=True))
        product = db.relationship(Product)

        __table_args__ = (db.UniqueConstraint("user_id", "product_id", name="uq_wishlist_user_product"),)

        def to_dict(self) -> dict:
            return {"id": self.id, "userId": self.user_id, "productId": self.product_id}

    app.Wishlist = Wishlist  # type: ignore[attr-defined]

    class SoldProduct(db.Model):  # type: ignore[valid-type]
        __tablename__ = "sold_products"

        id = db.Column(db.Integer, primary_key=True)
        product_id = db.Column(db.Integer, db.ForeignKey("products.id"), nullable=False, index=True)
        sold_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
        
        product = db.relationship(Product, backref=db.backref("sold_record", lazy=True))

        def to_dict(self) -> dict:
            return {
                "id": self.id,
                "productId": self.product_id,
                "soldAt": self.sold_at.isoformat(),
                "product": self.product.to_dict() if self.product else None
            }

    app.SoldProduct = SoldProduct  # type: ignore[attr-defined]

    class SignupOTP(db.Model):  # type: ignore[valid-type]
        __tablename__ = "signup_otps"

        id = db.Column(db.Integer, primary_key=True)
        email = db.Column(db.String(255), nullable=False, index=True)
        otp = db.Column(db.String(6), nullable=False)
        full_name = db.Column(db.String(120), nullable=False)
        department = db.Column(db.String(120), nullable=False)
        password_hash = db.Column(db.String(255), nullable=False)
        expires_at = db.Column(db.DateTime, nullable=False)
        verified = db.Column(db.Boolean, nullable=False, default=False)
        created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

        def is_valid(self) -> bool:
            return not self.verified and datetime.utcnow() < self.expires_at

    app.SignupOTP = SignupOTP  # type: ignore[attr-defined]

    class PasswordResetOTP(db.Model):  # type: ignore[valid-type]
        __tablename__ = "password_reset_otps"

        id = db.Column(db.Integer, primary_key=True)
        user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
        otp = db.Column(db.String(6), nullable=False)
        expires_at = db.Column(db.DateTime, nullable=False)
        verified = db.Column(db.Boolean, nullable=False, default=False)
        created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

        user = db.relationship(User, backref=db.backref("password_reset_otps", lazy=True))

        def is_valid(self) -> bool:
            return not self.verified and datetime.utcnow() < self.expires_at

    app.PasswordResetOTP = PasswordResetOTP  # type: ignore[attr-defined]

    class Advertisement(db.Model):  # type: ignore[valid-type]
        __tablename__ = "advertisements"

        id = db.Column(db.Integer, primary_key=True)
        title = db.Column(db.String(200), nullable=False)
        image_base64 = db.Column(db.Text, nullable=False)
        link_url = db.Column(db.String(500), nullable=True)
        active = db.Column(db.Boolean, nullable=False, default=True)
        display_order = db.Column(db.Integer, nullable=False, default=0)
        created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
        updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

        def to_dict(self) -> dict:
            return {
                "id": self.id,
                "title": self.title,
                "image": self.image_base64,
                "link": self.link_url,
                "active": self.active,
                "displayOrder": self.display_order,
                "createdAt": self.created_at.isoformat(),
                "updatedAt": self.updated_at.isoformat(),
            }

    app.Advertisement = Advertisement  # type: ignore[attr-defined]

    # Create tables if not present and ensure expected columns exist
    with app.app_context():
        db.create_all()

        # Lightweight migration: ensure 'approved', 'sold', 'sold_at' columns exist on products
        try:
            from sqlalchemy import inspect, text
            inspector = inspect(db.engine)
            cols = [c.get('name') or c.get('column_name') for c in inspector.get_columns('products')]
            dialect = db.engine.url.get_dialect().name
            
            if 'approved' not in cols:
                if dialect == 'mysql':
                    db.session.execute(text('ALTER TABLE products ADD COLUMN approved TINYINT(1) NULL DEFAULT NULL'))
                else:
                    db.session.execute(text('ALTER TABLE products ADD COLUMN approved BOOLEAN NULL DEFAULT NULL'))
                db.session.commit()
            else:
                # Fix approved column if it doesn't allow NULL
                if dialect == 'mysql':
                    try:
                        db.session.execute(text('ALTER TABLE products MODIFY COLUMN approved TINYINT(1) NULL DEFAULT NULL'))
                        db.session.commit()
                    except:
                        pass  # Column already correct
            
            if 'sold' not in cols:
                if dialect == 'mysql':
                    db.session.execute(text('ALTER TABLE products ADD COLUMN sold TINYINT(1) NOT NULL DEFAULT 0'))
                else:
                    db.session.execute(text('ALTER TABLE products ADD COLUMN sold BOOLEAN NOT NULL DEFAULT 0'))
                db.session.commit()
            
            if 'sold_at' not in cols:
                if dialect == 'mysql':
                    db.session.execute(text('ALTER TABLE products ADD COLUMN sold_at DATETIME NULL'))
                else:
                    db.session.execute(text('ALTER TABLE products ADD COLUMN sold_at TIMESTAMP NULL'))
                db.session.commit()
            
            if 'images_json' not in cols:
                db.session.execute(text('ALTER TABLE products ADD COLUMN images_json TEXT NULL'))
                db.session.commit()
        except Exception:
            # Ignore migration issues silently for now
            pass

    # Helpers
    EMAIL_PATTERN = re.compile(r"^(\d{2})([up])[a-z0-9]+@anjaconline\.org$", re.IGNORECASE)

    def validate_campus_email(email: str) -> tuple[bool, str | None]:
        match = EMAIL_PATTERN.match(email or "")
        if not match:
            return False, "Email must be like 23ucs047@anjaconline.org"

        year_prefix = int(match.group(1))
        degree_type = match.group(2).lower()
        admission_year = 2000 + year_prefix
        expiry_year = admission_year + (3 if degree_type == "u" else 2)
        expiry_date = datetime(expiry_year, 4, 30)  # April 30 of expiry year
        if datetime.utcnow() > expiry_date:
            return False, "Your campus account has expired. Access denied."
        return True, None

    # Routes to serve existing pages so same-origin fetch works without extra CORS configuration
    @app.get("/")
    def serve_root():
        return send_from_directory(app.static_folder, "login.html")

    @app.get("/login")
    def serve_login():
        return send_from_directory(app.static_folder, "login.html")

    @app.get("/signup")
    def serve_signup():
        return send_from_directory(app.static_folder, "signup.html")

    @app.get("/dash")
    def serve_dash():
        return send_from_directory(app.static_folder, "dash.html")

    # Helper function to send OTP email
    def send_otp_email(to_email: str, otp: str, purpose: str = "signup") -> bool:
        try:
            admin_email = os.environ.get("ADMIN_EMAIL", "23ucs047@anjaconline.org")
            admin_password = os.environ.get("ADMIN_EMAIL_PASSWORD", "gzro eitl wgps yqhs")
            
            if purpose == "password_reset":
                subject = "Campus Market - Password Reset OTP"
                body = f"Your Campus Market password reset OTP is: {otp}\n\nThis OTP will expire in 10 minutes.\n\nIf you did not request this, please ignore this email and your password will remain unchanged."
            else:
                subject = "Campus Market - Email Verification OTP"
                body = f"Your Campus Market verification OTP is: {otp}\n\nThis OTP will expire in 10 minutes.\n\nIf you did not request this, please ignore this email."
            
            msg = MIMEText(body)
            msg["Subject"] = subject
            msg["From"] = admin_email
            msg["To"] = to_email

            with smtplib.SMTP("smtp.gmail.com", 587) as server:
                server.starttls()
                server.login(admin_email, admin_password)
                server.send_message(msg)
            return True
        except Exception as e:
            print(f"Failed to send OTP email: {e}")
            return False

    # API endpoints
    @app.post("/api/signup/send-otp")
    def api_signup_send_otp():
        payload = request.get_json(silent=True) or {}
        full_name = (payload.get("name") or "").strip()
        department = (payload.get("department") or "").strip()
        email = (payload.get("email") or "").strip().lower()
        password = payload.get("password") or ""

        if not full_name or not department or not email or not password:
            return jsonify({"ok": False, "error": "All fields are required."}), 400

        is_valid, error = validate_campus_email(email)
        if not is_valid:
            return jsonify({"ok": False, "error": error}), 400

        if len(password) < 8:
            return jsonify({"ok": False, "error": "Password must be at least 8 characters."}), 400
        
        # Check for at least 1 symbol
        symbol_pattern = r'[!@#$%^&*()_+\-=\[\]{};\':"\\|,.<>\/?]'
        if not re.search(symbol_pattern, password):
            return jsonify({"ok": False, "error": "Password must include at least 1 symbol (!@#$%^&* etc.)."}), 400

        existing = User.query.filter_by(email=email).first()
        if existing:
            return jsonify({"ok": False, "error": "Account already exists for this email."}), 409

        # Generate 6-digit OTP
        otp = str(random.randint(100000, 999999))
        expires_at = datetime.utcnow() + timedelta(minutes=10)

        # Delete any existing unverified OTPs for this email
        SignupOTP.query.filter_by(email=email, verified=False).delete()

        # Store OTP with user details
        password_hash = generate_password_hash(password)
        otp_record = SignupOTP(
            email=email,
            otp=otp,
            full_name=full_name,
            department=department,
            password_hash=password_hash,
            expires_at=expires_at
        )
        db.session.add(otp_record)
        db.session.commit()

        # Send OTP via email
        if send_otp_email(email, otp):
            return jsonify({"ok": True, "message": "OTP sent to your email. Please check your inbox."})
        else:
            return jsonify({"ok": False, "error": "Failed to send OTP. Please try again."}), 500

    @app.post("/api/signup/verify-otp")
    def api_signup_verify_otp():
        payload = request.get_json(silent=True) or {}
        email = (payload.get("email") or "").strip().lower()
        otp = (payload.get("otp") or "").strip()

        if not email or not otp:
            return jsonify({"ok": False, "error": "Email and OTP are required."}), 400

        # Find the OTP record
        otp_record = SignupOTP.query.filter_by(email=email, otp=otp, verified=False).first()
        if not otp_record:
            return jsonify({"ok": False, "error": "Invalid OTP."}), 400

        if not otp_record.is_valid():
            return jsonify({"ok": False, "error": "OTP has expired. Please request a new one."}), 400

        # Create the user account
        user = User(
            full_name=otp_record.full_name,
            department=otp_record.department,
            email=otp_record.email,
            password_hash=otp_record.password_hash
        )
        db.session.add(user)
        
        # Mark OTP as verified
        otp_record.verified = True
        db.session.commit()
        
        # Set session
        session['user_id'] = user.id
        session['user_email'] = user.email

        return jsonify({"ok": True, "user": user.to_safe_dict(), "message": "Signup successful."}), 201

    @app.post("/api/signup")
    def api_signup():
        # Legacy endpoint - redirect to new OTP flow
        return jsonify({"ok": False, "error": "Please use the OTP verification flow."}), 400

    @app.post("/api/login")
    def api_login():
        payload = request.get_json(silent=True) or {}
        email = (payload.get("email") or "").strip().lower()
        password = payload.get("password") or ""

        if not email or not password:
            return jsonify({"ok": False, "error": "Email and password are required."}), 400

        user = User.query.filter_by(email=email).first()
        if not user or not check_password_hash(user.password_hash, password):
            return jsonify({"ok": False, "error": "Invalid email or password."}), 401
        
        # Set session
        session['user_id'] = user.id
        session['user_email'] = user.email

        return jsonify({"ok": True, "user": user.to_safe_dict(), "message": "Login successful."})

    @app.post("/api/forgot-password/send-otp")
    def api_forgot_password_send_otp():
        payload = request.get_json(silent=True) or {}
        email = (payload.get("email") or "").strip().lower()

        if not email:
            return jsonify({"ok": False, "error": "Email is required."}), 400

        user = User.query.filter_by(email=email).first()
        if not user:
            # Don't reveal if email exists or not for security
            return jsonify({"ok": True, "message": "If an account with that email exists, an OTP has been sent."})

        # Generate 6-digit OTP
        otp = str(random.randint(100000, 999999))
        expires_at = datetime.utcnow() + timedelta(minutes=10)

        # Delete any existing unverified OTPs for this user
        PasswordResetOTP.query.filter_by(user_id=user.id, verified=False).delete()

        # Store OTP
        otp_record = PasswordResetOTP(
            user_id=user.id,
            otp=otp,
            expires_at=expires_at
        )
        db.session.add(otp_record)
        db.session.commit()

        # Send OTP via email
        if send_otp_email(email, otp, purpose="password_reset"):
            return jsonify({"ok": True, "message": "OTP sent to your email. Please check your inbox."})
        else:
            return jsonify({"ok": False, "error": "Failed to send OTP. Please try again."}), 500

    @app.post("/api/forgot-password/verify-otp")
    def api_forgot_password_verify_otp():
        payload = request.get_json(silent=True) or {}
        email = (payload.get("email") or "").strip().lower()
        otp = (payload.get("otp") or "").strip()
        new_password = payload.get("newPassword") or ""

        if not email or not otp or not new_password:
            return jsonify({"ok": False, "error": "Email, OTP, and new password are required."}), 400

        # Validate password strength
        if len(new_password) < 8:
            return jsonify({"ok": False, "error": "Password must be at least 8 characters."}), 400
        
        # Check for at least 1 symbol
        symbol_pattern = r'[!@#$%^&*()_+\-=\[\]{};\':"\\|,.<>\/?]'
        if not re.search(symbol_pattern, new_password):
            return jsonify({"ok": False, "error": "Password must include at least 1 symbol (!@#$%^&* etc.)."}), 400

        # Find the user
        user = User.query.filter_by(email=email).first()
        if not user:
            return jsonify({"ok": False, "error": "Invalid email or OTP."}), 400

        # Find the OTP record
        otp_record = PasswordResetOTP.query.filter_by(user_id=user.id, otp=otp, verified=False).first()
        if not otp_record:
            return jsonify({"ok": False, "error": "Invalid OTP."}), 400

        if not otp_record.is_valid():
            return jsonify({"ok": False, "error": "OTP has expired. Please request a new one."}), 400

        # Update password
        user.password_hash = generate_password_hash(new_password)
        otp_record.verified = True
        db.session.commit()

        return jsonify({"ok": True, "message": "Password updated successfully."})

    @app.get("/api/products")
    def api_list_products():
        owner_email = (request.args.get("owner") or "").strip().lower()
        query = Product.query
        if owner_email:
            user = User.query.filter_by(email=owner_email).first()
            if not user:
                return jsonify({"ok": True, "products": []})
            query = query.filter_by(owner_id=user.id)
        else:
            # Public listing shows only approved and not sold products
            query = query.filter_by(approved=True, sold=False)
        products = query.order_by(Product.id.desc()).all()
        return jsonify({"ok": True, "products": [p.to_dict() for p in products]})

    @app.post("/api/products")
    def api_create_product():
        import json
        try:
            payload = request.get_json(silent=True) or {}
            name = (payload.get("name") or "").strip()
            price = (payload.get("price") or "").strip()
            contact = (payload.get("contact") or "").strip()
            desc = (payload.get("desc") or "").strip()
            owner_email = (payload.get("owner") or "").strip().lower()
            
            # Support both old single image and new multiple images
            images = payload.get("images") or []
            if not images and payload.get("img"):
                images = [payload.get("img")]
            
            if not all([name, price, contact, desc, owner_email]):
                return jsonify({"ok": False, "error": "All fields are required."}), 400
            
            if not images or len(images) < 1:
                return jsonify({"ok": False, "error": "At least one image is required."}), 400
            
            if len(images) > 4:
                return jsonify({"ok": False, "error": "Maximum 4 images allowed."}), 400

            user = User.query.filter_by(email=owner_email).first()
            if not user:
                return jsonify({"ok": False, "error": "Owner not found."}), 404

            product = Product(
                name=name,
                price=price,
                description=desc,
                contact_number=contact,
                image_base64=images[0],  # First image for backward compatibility
                images_json=json.dumps(images),
                owner_id=user.id,
            )
            db.session.add(product)
            db.session.commit()
            return jsonify({"ok": True, "product": product.to_dict()}), 201
        except Exception as e:
            print(f"Error creating product: {e}")
            return jsonify({"ok": False, "error": f"Server error: {str(e)}"}), 500

    # Wishlist endpoints
    @app.get("/api/wishlist")
    def api_list_wishlist():
        owner_email = (request.args.get("owner") or "").strip().lower()
        if not owner_email:
            return jsonify({"ok": False, "error": "Owner is required."}), 400
        user = User.query.filter_by(email=owner_email).first()
        if not user:
            return jsonify({"ok": True, "products": []})
        # Show approved products in wishlist (including sold ones so user can see status)
        items = (
            Wishlist.query.filter_by(user_id=user.id)
            .join(Product, Wishlist.product_id == Product.id)
            .filter(Product.approved == True)  # noqa: E712
            .order_by(Wishlist.created_at.desc())
            .all()
        )
        return jsonify({"ok": True, "products": [i.product.to_dict() for i in items]})

    @app.get("/api/wishlist/ids")
    def api_list_wishlist_ids():
        owner_email = (request.args.get("owner") or "").strip().lower()
        if not owner_email:
            return jsonify({"ok": False, "error": "Owner is required."}), 400
        user = User.query.filter_by(email=owner_email).first()
        if not user:
            return jsonify({"ok": True, "ids": []})
        ids = [w.product_id for w in Wishlist.query.filter_by(user_id=user.id).all()]
        return jsonify({"ok": True, "ids": ids})

    @app.post("/api/wishlist")
    def api_add_wishlist():
        payload = request.get_json(silent=True) or {}
        owner_email = (payload.get("owner") or "").strip().lower()
        product_id = int(payload.get("productId") or 0)
        if not owner_email or not product_id:
            return jsonify({"ok": False, "error": "owner and productId are required."}), 400
        user = User.query.filter_by(email=owner_email).first()
        product = Product.query.get(product_id)
        if not user or not product:
            return jsonify({"ok": False, "error": "User or product not found."}), 404
        existing = Wishlist.query.filter_by(user_id=user.id, product_id=product_id).first()
        if existing:
            return jsonify({"ok": True, "message": "Already in wishlist."})
        w = Wishlist(user_id=user.id, product_id=product_id)
        db.session.add(w)
        db.session.commit()
        return jsonify({"ok": True})

    @app.delete("/api/wishlist")
    def api_remove_wishlist():
        owner_email = (request.args.get("owner") or "").strip().lower()
        product_id = int(request.args.get("productId") or 0)
        if not owner_email or not product_id:
            return jsonify({"ok": False, "error": "owner and productId are required."}), 400
        user = User.query.filter_by(email=owner_email).first()
        if not user:
            return jsonify({"ok": False, "error": "User not found."}), 404
        existing = Wishlist.query.filter_by(user_id=user.id, product_id=product_id).first()
        if not existing:
            return jsonify({"ok": True})
        db.session.delete(existing)
        db.session.commit()
        return jsonify({"ok": True})

    # Admin: approve/reject products
    ADMIN_EMAIL_CONF = os.environ.get("ADMIN_EMAIL", "23ucs047@anjaconline.org")

    def is_admin(email: str) -> bool:
        return email and email.lower() == ADMIN_EMAIL_CONF.lower()

    @app.get("/api/admin/info")
    def api_admin_info():
        # Expose which email is configured as admin on the server
        return jsonify({"ok": True, "adminEmail": ADMIN_EMAIL_CONF})

    @app.get("/api/admin/products")
    def api_admin_list_products():
        admin_email = (request.args.get("adminEmail") or "").strip().lower()
        if not is_admin(admin_email):
            return jsonify({"ok": False, "error": "Admin only."}), 403
        status = (request.args.get("approved") or "pending").lower()
        query = Product.query
        if status == "approved":
            query = query.filter_by(approved=True, sold=False)
        elif status == "rejected":
            query = query.filter_by(approved=False, sold=False)
        elif status == "pending":
            query = query.filter(Product.approved.is_(None), Product.sold == False)
        elif status == "sold":
            # Show all sold products
            query = query.filter_by(sold=True)
        elif status == "all":
            # Show only approved and rejected products (not pending, not sold)
            query = query.filter(Product.approved.isnot(None), Product.sold == False)
        # else return all products
        products = query.order_by(Product.id.desc()).all()
        return jsonify({"ok": True, "products": [p.to_dict() for p in products]})

    @app.put("/api/admin/products/<int:product_id>/approve")
    def api_admin_approve_product(product_id: int):
        payload = request.get_json(silent=True) or {}
        admin_email = (payload.get("adminEmail") or "").strip().lower()
        if not is_admin(admin_email):
            return jsonify({"ok": False, "error": "Admin only."}), 403
        approved = bool(payload.get("approved", True))
        product = Product.query.get(product_id)
        if not product:
            return jsonify({"ok": False, "error": "Product not found."}), 404
        product.approved = approved
        db.session.commit()
        return jsonify({"ok": True, "product": product.to_dict()})

    @app.put("/api/products/<int:product_id>")
    def api_update_product(product_id: int):
        import json
        payload = request.get_json(silent=True) or {}
        owner_email = (payload.get("owner") or "").strip().lower()
        if not owner_email:
            return jsonify({"ok": False, "error": "Owner is required."}), 400

        product = Product.query.get(product_id)
        if not product:
            return jsonify({"ok": False, "error": "Product not found."}), 404

        if product.owner.email.lower() != owner_email:
            return jsonify({"ok": False, "error": "Not authorized to edit this product."}), 403

        name = (payload.get("name") or product.name).strip()
        price = (payload.get("price") or product.price).strip()
        contact = (payload.get("contact") or product.contact_number).strip()
        desc = (payload.get("desc") or product.description).strip()
        
        # Handle images update
        if "images" in payload:
            images = payload.get("images") or []
            if len(images) < 1:
                return jsonify({"ok": False, "error": "At least one image is required."}), 400
            if len(images) > 4:
                return jsonify({"ok": False, "error": "Maximum 4 images allowed."}), 400
            product.images_json = json.dumps(images)
            product.image_base64 = images[0]
        elif "img" in payload:
            # Legacy single image update
            img = payload.get("img")
            product.image_base64 = img
            if not product.images_json:
                product.images_json = json.dumps([img])

        if not all([name, price, contact, desc]):
            return jsonify({"ok": False, "error": "All fields are required."}), 400

        product.name = name
        product.price = price
        product.contact_number = contact
        product.description = desc
        db.session.commit()
        return jsonify({"ok": True, "product": product.to_dict()})

    @app.delete("/api/products/<int:product_id>")
    def api_delete_product(product_id: int):
        owner_email = (request.args.get("owner") or "").strip().lower()
        if not owner_email:
            return jsonify({"ok": False, "error": "Owner is required."}), 400

        product = Product.query.get(product_id)
        if not product:
            return jsonify({"ok": False, "error": "Product not found."}), 404

        if product.owner.email.lower() != owner_email:
            return jsonify({"ok": False, "error": "Not authorized to delete this product."}), 403

        db.session.delete(product)
        db.session.commit()
        return jsonify({"ok": True})

    @app.put("/api/products/<int:product_id>/sold")
    def api_mark_product_sold(product_id: int):
        payload = request.get_json(silent=True) or {}
        owner_email = (payload.get("owner") or "").strip().lower()
        if not owner_email:
            return jsonify({"ok": False, "error": "Owner is required."}), 400

        product = Product.query.get(product_id)
        if not product:
            return jsonify({"ok": False, "error": "Product not found."}), 404

        if product.owner.email.lower() != owner_email:
            return jsonify({"ok": False, "error": "Not authorized to mark this product as sold."}), 403

        # Check if product is approved before allowing it to be marked as sold
        if product.approved != True:
            return jsonify({"ok": False, "error": "Only approved products can be marked as sold."}), 400

        # Create a copy of product data before deletion
        product_data = product.to_dict()
        sold_at = datetime.utcnow()
        
        # Create entry in sold_products table with product snapshot
        sold_record = SoldProduct(product_id=product_id, sold_at=sold_at)
        db.session.add(sold_record)
        
        # Mark product as sold (keeps it in products table with sold flag)
        product.sold = True
        product.sold_at = sold_at
        
        db.session.commit()
        
        return jsonify({"ok": True, "product": product_data})

    @app.get("/api/admin/sold-products")
    def api_admin_list_sold_products():
        admin_email = (request.args.get("adminEmail") or "").strip().lower()
        if not is_admin(admin_email):
            return jsonify({"ok": False, "error": "Admin only."}), 403
        
        sold_records = SoldProduct.query.order_by(SoldProduct.sold_at.desc()).all()
        return jsonify({"ok": True, "soldProducts": [s.to_dict() for s in sold_records]})

    # Advertisement management endpoints
    @app.get("/api/ads")
    def api_list_ads():
        """Public endpoint - returns only active ads ordered by display_order"""
        ads = Advertisement.query.filter_by(active=True).order_by(Advertisement.display_order.asc(), Advertisement.id.desc()).all()
        return jsonify({"ok": True, "ads": [ad.to_dict() for ad in ads]})

    @app.get("/api/admin/ads")
    def api_admin_list_ads():
        """Admin endpoint - returns all ads"""
        admin_email = (request.args.get("adminEmail") or "").strip().lower()
        if not is_admin(admin_email):
            return jsonify({"ok": False, "error": "Admin only."}), 403
        
        ads = Advertisement.query.order_by(Advertisement.display_order.asc(), Advertisement.id.desc()).all()
        return jsonify({"ok": True, "ads": [ad.to_dict() for ad in ads]})

    @app.post("/api/admin/ads")
    def api_admin_create_ad():
        """Create a new advertisement"""
        payload = request.get_json(silent=True) or {}
        admin_email = (payload.get("adminEmail") or "").strip().lower()
        if not is_admin(admin_email):
            return jsonify({"ok": False, "error": "Admin only."}), 403
        
        title = (payload.get("title") or "").strip()
        image = (payload.get("image") or "").strip()
        link = (payload.get("link") or "").strip()
        display_order = int(payload.get("displayOrder", 0))
        
        if not title or not image:
            return jsonify({"ok": False, "error": "Title and image are required."}), 400
        
        ad = Advertisement(
            title=title,
            image_base64=image,
            link_url=link if link else None,
            display_order=display_order,
            active=True
        )
        db.session.add(ad)
        db.session.commit()
        
        return jsonify({"ok": True, "ad": ad.to_dict()}), 201

    @app.put("/api/admin/ads/<int:ad_id>")
    def api_admin_update_ad(ad_id: int):
        """Update an advertisement"""
        payload = request.get_json(silent=True) or {}
        admin_email = (payload.get("adminEmail") or "").strip().lower()
        if not is_admin(admin_email):
            return jsonify({"ok": False, "error": "Admin only."}), 403
        
        ad = Advertisement.query.get(ad_id)
        if not ad:
            return jsonify({"ok": False, "error": "Ad not found."}), 404
        
        if "title" in payload:
            ad.title = (payload.get("title") or "").strip()
        if "image" in payload:
            ad.image_base64 = (payload.get("image") or "").strip()
        if "link" in payload:
            link = (payload.get("link") or "").strip()
            ad.link_url = link if link else None
        if "displayOrder" in payload:
            ad.display_order = int(payload.get("displayOrder", 0))
        if "active" in payload:
            ad.active = bool(payload.get("active"))
        
        ad.updated_at = datetime.utcnow()
        db.session.commit()
        
        return jsonify({"ok": True, "ad": ad.to_dict()})

    @app.delete("/api/admin/ads/<int:ad_id>")
    def api_admin_delete_ad(ad_id: int):
        """Delete an advertisement"""
        admin_email = (request.args.get("adminEmail") or "").strip().lower()
        if not is_admin(admin_email):
            return jsonify({"ok": False, "error": "Admin only."}), 403
        
        ad = Advertisement.query.get(ad_id)
        if not ad:
            return jsonify({"ok": False, "error": "Ad not found."}), 404
        
        db.session.delete(ad)
        db.session.commit()
        
        return jsonify({"ok": True})

    @app.put("/api/admin/ads/<int:ad_id>/toggle")
    def api_admin_toggle_ad(ad_id: int):
        """Toggle ad active status"""
        payload = request.get_json(silent=True) or {}
        admin_email = (payload.get("adminEmail") or "").strip().lower()
        if not is_admin(admin_email):
            return jsonify({"ok": False, "error": "Admin only."}), 403
        
        ad = Advertisement.query.get(ad_id)
        if not ad:
            return jsonify({"ok": False, "error": "Ad not found."}), 404
        
        ad.active = not ad.active
        ad.updated_at = datetime.utcnow()
        db.session.commit()
        
        return jsonify({"ok": True, "ad": ad.to_dict()})

    return app


if __name__ == "__main__":
    app = create_app()
    # Use 0.0.0.0 to allow access from other devices on the network if needed
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=True)