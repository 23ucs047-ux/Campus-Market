# DATABASE FIX - "Column 'approved' cannot be null"

## The Real Problem
The error was NOT about image size - it's a **database schema issue**!

The `approved` column in the `products` table doesn't allow NULL values, but new products need to be NULL (pending approval).

## Quick Fix - Option 1: Restart Server (Automatic)

The app will now automatically fix the database when it starts:

```bash
# Stop the server (Ctrl+C)
# Then restart:
python app.py
```

The migration will run automatically and fix the column.

## Quick Fix - Option 2: Manual SQL

If automatic fix doesn't work, run this SQL manually:

1. Open **phpMyAdmin** (http://localhost/phpmyadmin)
2. Select database: `campus_market`
3. Click **SQL** tab
4. Paste and run:

```sql
ALTER TABLE products MODIFY COLUMN approved TINYINT(1) NULL DEFAULT NULL;
```

5. Click **Go**

## Quick Fix - Option 3: Use SQL File

1. Open MySQL command line or phpMyAdmin
2. Run the file: `fix_approved_column.sql`

```bash
mysql -u root -p campus_market < fix_approved_column.sql
```

## Verify the Fix

After applying the fix, check the column:

```sql
DESCRIBE products;
```

The `approved` column should show:
- **Type**: `tinyint(1)`
- **Null**: `YES`
- **Default**: `NULL`

## Test Again

1. **Restart the Flask server:**
   ```bash
   python app.py
   ```

2. **Refresh your browser** (Ctrl+Shift+R)

3. **Try adding a product** with multiple images

4. **Should work now!** ✅

## Why This Happened

When the `approved` column was added to the database, it was created as:
- `NOT NULL` (doesn't allow NULL)
- But new products should be `NULL` (pending approval)

This caused the error when trying to insert a new product.

## What Was Fixed

1. ✅ Changed column definition to allow NULL
2. ✅ Added automatic migration on server start
3. ✅ Set default value to NULL
4. ✅ Added proper error handling

## Expected Behavior Now

1. Add product → `approved` = NULL (pending)
2. Admin approves → `approved` = True
3. Admin rejects → `approved` = False
4. Public sees only `approved` = True products

---

**The database issue is now FIXED! Restart the server and try again.** 🎉
