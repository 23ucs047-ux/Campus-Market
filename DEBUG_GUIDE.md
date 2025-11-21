# Debug Guide - Products Not Showing

## Quick Diagnosis

### Step 1: Check if Product Was Saved

1. **Open test page:** `http://localhost:5000/test_api.html`
2. **Look at the results:**
   - If it shows "Found X product(s)" → Products ARE saved, rendering issue
   - If it shows "No products found" → Products NOT saved, database issue

### Step 2: Check Database Status

Run this command in terminal:
```bash
python check_database.py
```

This will show:
- ✅ Database table structure
- ✅ If 'approved' column allows NULL
- ✅ If 'images_json' column exists
- ✅ Total products count
- ✅ Recent products list

### Step 3: Check Browser Console

1. Go to My Products page
2. Press F12 → Console tab
3. Look for:
   - "My products response: {...}" 
   - "Rendering X products"
   - Any red errors

## Common Issues & Solutions

### Issue 1: "Column 'approved' cannot be null"
**Symptom:** Error when adding product
**Fix:** Run in phpMyAdmin:
```sql
ALTER TABLE products MODIFY COLUMN approved TINYINT(1) NULL DEFAULT NULL;
```
Then restart server.

### Issue 2: Products saved but not showing in "My Products"
**Symptom:** test_api.html shows products, but My Products page is empty
**Cause:** JavaScript rendering error or email mismatch
**Fix:** 
1. Check browser console for errors
2. Verify email matches: `sessionStorage.getItem("user")`

### Issue 3: Products not saved at all
**Symptom:** test_api.html shows "No products found"
**Possible causes:**
1. Database error during save (check server logs)
2. Transaction not committed
3. User not found (email mismatch)

**Fix:**
1. Check server terminal for Python errors
2. Verify you're logged in: `sessionStorage.getItem("user")`
3. Try adding product again with console open

### Issue 4: "My Products" shows blank page
**Symptom:** White/blank page, no error
**Cause:** JavaScript error preventing page load
**Fix:**
1. Hard refresh: Ctrl+Shift+R
2. Check console for errors
3. Clear browser cache

## Detailed Debugging Steps

### A. Verify Login Status
Open browser console and run:
```javascript
const user = JSON.parse(sessionStorage.getItem("user"));
console.log("Current user:", user);
```

Should show: `{id: X, name: "...", email: "...@anjaconline.org", ...}`

If null → You're not logged in, login first

### B. Test API Manually
In browser console:
```javascript
// Test getting your products
fetch('/api/products?owner=' + encodeURIComponent(user.email))
  .then(r => r.json())
  .then(d => console.log('My products:', d))
  .catch(e => console.error('Error:', e));
```

Expected response:
```json
{
  "ok": true,
  "products": [...]
}
```

### C. Check Server Logs
Look at terminal where `python app.py` is running:
- Any Python errors?
- Any database errors?
- Any 500 errors?

### D. Verify Database Directly
Open phpMyAdmin:
1. Select database: `campus_market`
2. Click table: `products`
3. Click "Browse"
4. Do you see your products?

If YES → Rendering issue
If NO → Products not being saved

## Quick Fixes

### Fix 1: Reset Everything
```bash
# Stop server (Ctrl+C)
# Restart server
python app.py
# Hard refresh browser (Ctrl+Shift+R)
```

### Fix 2: Clear Session and Re-login
In browser console:
```javascript
sessionStorage.clear();
window.location.href = '/login';
```

### Fix 3: Check Email Match
In browser console:
```javascript
const user = JSON.parse(sessionStorage.getItem("user"));
console.log("Session email:", user.email);

// Then check what API returns
fetch('/api/products?owner=' + encodeURIComponent(user.email))
  .then(r => r.json())
  .then(d => {
    console.log("Products for", user.email, ":", d.products.length);
    if (d.products.length > 0) {
      console.log("Product owners:", d.products.map(p => p.owner));
    }
  });
```

## What to Share for Help

If still not working, share:

1. **Output of check_database.py**
2. **Screenshot of test_api.html results**
3. **Browser console output** (F12 → Console)
4. **Server terminal output** (any errors?)
5. **Answer these:**
   - Did you get success message when adding product?
   - Can you see product on home page?
   - What does test_api.html show?

## Expected Working Flow

1. ✅ Add product → Success message
2. ✅ Product appears on home page (after admin approval)
3. ✅ Product appears in "My Products" (immediately, even if pending)
4. ✅ test_api.html shows the product
5. ✅ check_database.py shows product count > 0

If any step fails, that's where the issue is!
