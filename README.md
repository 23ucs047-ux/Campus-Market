## Campus Market - Flask + SQLAlchemy (MySQL Only)

### Setup

1. Create and activate a virtual environment (Windows PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
pip install -r requirements.txt
```

3. Configure the database (MySQL is REQUIRED). Set these environment variables:

```powershell
$env:MYSQL_HOST="localhost"
$env:MYSQL_PORT="3306"   # optional
$env:MYSQL_DB="campus_market"
$env:MYSQL_USER="your_user"
$env:MYSQL_PASSWORD="your_password"
# Alternatively, provide a full SQLAlchemy URL (must be MySQL):
# $env:DATABASE_URL="mysql+pymysql://user:pass@host:3306/campus_market?charset=utf8mb4"
```

Ensure the MySQL database exists and the user has privileges. Example to create DB:

```sql
CREATE DATABASE campus_market CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

4. Run the server (serves the existing HTML files and the API):

```powershell
python app.py
```

Then open `http://127.0.0.1:5000/`.

### API Endpoints

- POST `/api/signup` → body: `{ name, department, email, password }`
- POST `/api/login` → body: `{ email, password }`
- POST `/api/forgot-password` → body: `{ email }` (generates secure reset token)
- POST `/api/reset-password` → body: `{ email, newPassword, resetToken }` (resets password with token)
- GET `/api/products` → list products
- POST `/api/products` → body: `{ name, price, contact, desc, img, owner }`
- PUT `/api/products/:id` → update (owner only)
- DELETE `/api/products/:id` → delete (owner only)
- GET `/api/admin/products?approved=pending|approved|all&adminEmail=...`
- PUT `/api/admin/products/:id/approve` → body: `{ approved: true|false, adminEmail }`

Responses use `{ ok, message?, error?, user? }`.

### Notes

- Emails must match `23ucs047@anjaconline.org` pattern and not be expired.
- Passwords are hashed with Werkzeug.
- The app requires MySQL. It auto-builds the URL from `MYSQL_*` env vars if set, or uses `DATABASE_URL`.
- Set `ADMIN_EMAIL` env var to enable admin review workflow. Public listing shows only approved products.
- The server also serves `login.html`, `signup.html`, and `dash.html` for same-origin fetch.
- Products are persisted in MySQL instead of localStorage.


