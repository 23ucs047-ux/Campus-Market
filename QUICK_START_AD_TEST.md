# 🚀 Quick Start: Test Ad Upload & Display

## Step-by-Step Guide to Test Your Ad System

### 📋 Prerequisites
1. Make sure your Flask server is running
2. Make sure MySQL/MariaDB is running (XAMPP)

---

## 🎯 Method 1: Using Test Page (Easiest)

### Step 1: Start Server
```bash
cd c:\xampp\htdocs\vicky p
python app.py
```

### Step 2: Open Test Page
Open in browser:
```
http://localhost:5000/test_ad_system.html
```

### Step 3: Follow On-Screen Instructions
The test page will guide you through:
1. ✅ Check system status
2. ✅ Go to admin panel
3. ✅ Upload an ad
4. ✅ View the ad display
5. ✅ Test random display
6. ✅ Test action-based display

---

## 🎯 Method 2: Manual Testing

### Step 1: Start Server
```bash
python app.py
```
You should see:
```
* Running on http://0.0.0.0:5000
* Running on http://127.0.0.1:5000
```

### Step 2: Access Admin Panel
1. Open: `http://localhost:5000/admin.html`
2. Enter admin email: `23ucs047@anjaconline.org` (or your configured admin email)
3. Select **"Manage Ads"** from the dropdown

### Step 3: Add Your First Ad
1. Click **"➕ Add New Advertisement"**
2. Fill in the form:
   - **Title**: "Test Advertisement"
   - **Link**: https://example.com (optional)
   - **Display Order**: 0
   - **Image**: Upload any image (banner-style recommended)
3. Click **"Save"**

### Step 4: Verify Ad Was Created
- You should see your ad appear in the admin panel
- It should show as "✅ Active"
- The image preview should be visible

### Step 5: Test Display on Home Page
1. Open: `http://localhost:5000/dash.html`
2. Refresh the page several times
3. You should see the ad appear about 50% of the time (random display)

### Step 6: Test Action-Based Display
1. On the home page, click **"➕ Add Product"**
2. Fill in product details and add it
3. After successful submission, the ad should display immediately

### Step 7: Test on Products Page
1. Open: `http://localhost:5000/product.html`
2. The ad may appear (40% chance)
3. Mark a product as sold → Ad displays immediately

---

## 🎨 Sample Test Ad Specifications

### Quick Test Image
You can use any image, but here are recommendations:

**Size**: 1200x400px (banner format)
**Format**: JPG or PNG
**Content**: 
- Your logo or brand name
- Clear text/message
- Call-to-action button
- Bright colors

### Where to Get Test Images
1. Create in Canva (free): https://canva.com
2. Use placeholder: https://via.placeholder.com/1200x400
3. Use your own banner image

---

## ✅ Verification Checklist

After uploading an ad, verify:

- [ ] Ad appears in admin panel "Manage Ads" view
- [ ] Ad shows "✅ Active" status
- [ ] Image preview is visible
- [ ] Can toggle active/inactive
- [ ] Can edit ad details
- [ ] Ad displays on home page (refresh several times)
- [ ] Ad displays after adding product
- [ ] Ad displays on products page
- [ ] Clicking ad opens link (if URL provided)
- [ ] "Sponsored" badge is visible

---

## 🔧 Troubleshooting

### Issue: "Failed to load ads"
**Solution:**
1. Check if server is running: `python app.py`
2. Verify database is running (XAMPP MySQL)
3. Check browser console for errors (F12)

### Issue: "No active ads found"
**Solution:**
1. Make sure you saved the ad in admin panel
2. Verify ad is marked as "Active"
3. Check admin email is correct

### Issue: "Image not uploading"
**Solution:**
1. Check image size (must be under 5MB)
2. Use common formats (JPG, PNG, WebP)
3. Try a smaller image

### Issue: "Ad not displaying on pages"
**Solution:**
1. Remember: Random display = 50% chance on home, 40% on products
2. Refresh multiple times to see it
3. Or trigger action-based display (add product, mark sold)
4. Check browser console for JavaScript errors

### Issue: "Server not starting"
**Solution:**
```bash
# Check if port 5000 is in use
netstat -ano | findstr :5000

# Kill process if needed
taskkill /PID <process_id> /F

# Restart server
python app.py
```

---

## 🎯 Quick Test Commands

### Check if server is running:
```bash
curl http://localhost:5000/api/ads
```

### Expected response:
```json
{
  "ok": true,
  "ads": []
}
```

### Or with ads:
```json
{
  "ok": true,
  "ads": [
    {
      "id": 1,
      "title": "Test Ad",
      "image": "data:image/jpeg;base64,...",
      "link": "https://example.com",
      "active": true,
      "displayOrder": 0
    }
  ]
}
```

---

## 📊 Testing Different Scenarios

### Scenario 1: Random Display Test
```
1. Open home page
2. Refresh 10 times
3. Ad should appear ~5 times (50% probability)
```

### Scenario 2: Action-Based Display Test
```
1. Add a product
2. Ad displays immediately (100%)
3. Mark product as sold
4. Ad displays again (100%)
```

### Scenario 3: Multiple Ads Test
```
1. Add 3 different ads in admin
2. Refresh pages multiple times
3. Different ads should appear randomly
```

### Scenario 4: Edit Ad Test
```
1. Create an ad
2. View it on home page
3. Edit the ad in admin (change image/title)
4. Refresh home page
5. Updated ad should display
```

---

## 🎉 Success Indicators

You'll know everything is working when:

✅ Admin panel loads without errors
✅ Can upload and save ads
✅ Ads appear in admin "Manage Ads" view
✅ Ads display on home page (sometimes)
✅ Ads display after adding products (always)
✅ Can toggle ads active/inactive
✅ Can edit and delete ads
✅ Different ads rotate randomly
✅ Clicking ads opens links
✅ Animations are smooth

---

## 📞 Need Help?

1. **Check test page**: `http://localhost:5000/test_ad_system.html`
2. **Check browser console**: Press F12, look for errors
3. **Check server logs**: Look at terminal where `python app.py` is running
4. **Verify database**: Make sure MySQL is running in XAMPP

---

## 🚀 Next Steps After Testing

Once everything works:

1. ✅ Delete test ads
2. ✅ Create real advertisements
3. ✅ Start contacting potential advertisers
4. ✅ Set pricing structure
5. ✅ Begin generating revenue! 💰

---

**Happy Testing!** 🎉

Your ad system is ready to generate revenue! 🚀💵
