# Troubleshooting: "Unexpected token '<', '<!doctype'..." Error

## What This Error Means
This error occurs when the frontend expects JSON but receives HTML instead. This typically means:
1. **The Flask server crashed or isn't running**
2. **The server returned an error page (HTML) instead of JSON**
3. **The route isn't being handled properly**

## Step-by-Step Fix

### Step 1: Check if Server is Running
1. Open terminal/command prompt
2. Navigate to your project folder:
   ```bash
   cd "c:\xampp\htdocs\vicky p"
   ```
3. Start the server:
   ```bash
   python app.py
   ```
4. You should see:
   ```
   * Running on http://127.0.0.1:5000
   * Running on http://0.0.0.0:5000
   ```
5. **If you see errors**, read them carefully and fix them first

### Step 2: Check Browser Console
1. Open your browser (Chrome/Edge)
2. Press **F12** to open DevTools
3. Go to **Console** tab
4. Look for error messages
5. Go to **Network** tab
6. Try adding a product
7. Click on the failed request
8. Check the **Response** tab - what does it show?

### Step 3: Test with Single Small Image First
1. **Don't use 4 images yet**
2. Select **ONE small image** (< 500KB)
3. Fill all fields
4. Click "Add"
5. Check if it works

### Step 4: Check Compression is Working
1. Open browser console (F12)
2. Select an image
3. Look for console message: `Compressed filename.jpg: XXXkB → YYYkB`
4. If you don't see this, compression isn't working

### Step 5: Verify Server Logs
When you click "Add", check the terminal where `python app.py` is running:
- **Good**: No errors, just request logs
- **Bad**: Python errors, tracebacks, crashes

## Common Causes & Solutions

### Cause 1: Server Not Running
**Symptoms**: All API calls fail, page doesn't load
**Solution**: 
```bash
python app.py
```

### Cause 2: Database Connection Error
**Symptoms**: Server starts but crashes on first request
**Solution**: 
- Check MySQL/XAMPP is running
- Verify database `campus_market` exists
- Check `.env` file has correct credentials

### Cause 3: Images Still Too Large
**Symptoms**: Works with 1 image, fails with 3-4 images
**Solution**: 
- Reduce compression quality in `dash.html` line 423:
  ```javascript
  function compressImage(file, maxWidth = 400, maxHeight = 400, quality = 0.5) {
  ```
- Use smaller images (< 1MB each)

### Cause 4: Python Error in Backend
**Symptoms**: Server logs show errors
**Solution**: 
- Read the error message carefully
- Check if `images_json` column exists in database
- Try restarting server

### Cause 5: CORS Error
**Symptoms**: Console shows CORS error
**Solution**: 
- Make sure you're accessing via `http://localhost:5000`
- Not via `file://` or different port

### Cause 6: JSON Parsing Error
**Symptoms**: Error mentions JSON parsing
**Solution**: 
- Check if images are valid base64
- Verify no special characters in product name/description
- Try with simple ASCII text first

## Quick Diagnostic Commands

### Test 1: Check if server responds
Open browser, go to: `http://localhost:5000/api/admin/info`
- **Good**: Shows JSON with admin email
- **Bad**: Connection refused or HTML error page

### Test 2: Check database connection
In Python terminal:
```python
from app import create_app
app = create_app()
with app.app_context():
    from app import db
    print(db.engine.table_names())
```
Should show list of tables including `products`

### Test 3: Manual API test
Use browser console:
```javascript
fetch('/api/products')
  .then(r => r.json())
  .then(d => console.log(d))
  .catch(e => console.error(e))
```
Should show list of products

## Advanced Debugging

### Enable Detailed Logging
Add to `app.py` after `app = Flask(...)`:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
app.logger.setLevel(logging.DEBUG)
```

### Check Request Size
In browser console before clicking "Add":
```javascript
const payload = { 
  name: 'test', 
  price: '100', 
  desc: 'test', 
  contact: '1234567890',
  images: selectedImages,
  owner: currentUser.email 
};
const size = new Blob([JSON.stringify(payload)]).size;
console.log('Payload size:', (size/1024/1024).toFixed(2), 'MB');
```
- **Good**: < 5MB
- **Bad**: > 10MB (reduce image quality)

### Test Compression Manually
In browser console:
```javascript
async function testCompress() {
  const input = document.getElementById('productImages');
  input.click();
  // After selecting file:
  const file = input.files[0];
  console.log('Original:', (file.size/1024).toFixed(0), 'KB');
  const compressed = await compressImage(file);
  console.log('Compressed:', (compressed.length*0.75/1024).toFixed(0), 'KB');
}
```

## If Nothing Works

### Nuclear Option: Reset Everything
1. Stop the server (Ctrl+C)
2. Delete `__pycache__` folder
3. Restart MySQL/XAMPP
4. Restart server:
   ```bash
   python app.py
   ```
5. Hard refresh browser (Ctrl+Shift+R)
6. Try with ONE tiny image (< 100KB)

### Get More Information
1. Take screenshot of:
   - Browser console (F12 → Console tab)
   - Network tab showing failed request
   - Terminal showing server logs
2. Check server terminal for Python errors
3. Note exactly when error occurs (immediately, after delay, etc.)

## Expected Behavior

### ✅ Working Correctly
1. Select images → See "Compressing image..." message
2. Images appear in preview grid
3. Click "Add" → Button shows "Adding..."
4. After 1-2 seconds → Success message
5. Product appears in dashboard (after admin approval)

### ❌ Not Working
1. Click "Add" → Immediate error
2. Button stays as "Adding..." forever
3. Network error with HTML response
4. Server crashes/restarts

## Still Having Issues?

Check these files have been updated:
- ✅ `app.py` - Line 63 has `MAX_CONTENT_LENGTH = 50 * 1024 * 1024`
- ✅ `app.py` - Line 515-558 has try-catch in `api_create_product()`
- ✅ `dash.html` - Line 423 has `compressImage()` function
- ✅ `dash.html` - Line 365 has `onclick="addProduct(event)"`

## Contact Points
If error persists:
1. Share server terminal output
2. Share browser console errors
3. Share Network tab response
4. Specify: How many images? What size? What format?
