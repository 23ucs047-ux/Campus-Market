# Multi-Image Feature - Testing Guide

## Prerequisites
1. Ensure MySQL/XAMPP is running
2. Database `campus_market` exists
3. Python dependencies installed: `flask`, `flask-sqlalchemy`, `flask-cors`, `pymysql`, `python-dotenv`

## How to Test

### Step 1: Start the Application
```bash
cd "c:\xampp\htdocs\vicky p"
python app.py
```

The server should start on `http://localhost:5000`

### Step 2: Login/Signup
1. Open browser and go to `http://localhost:5000`
2. Create a new account or login with existing credentials
3. You'll be redirected to the dashboard

### Step 3: Test Adding Product with Multiple Images

#### Test Case 1: Add Product with Single Image
1. Click "➕ Add Product" button
2. Click the "+" box to select 1 image
3. Verify image preview appears
4. Verify counter shows "1/4 images"
5. Fill product details (name, price, contact, description)
6. Click "Add" button
7. ✅ Product should be created successfully

#### Test Case 2: Add Product with Multiple Images (2-4)
1. Click "➕ Add Product" button
2. Click "+" and select multiple images (try 3 images)
3. Verify all 3 previews appear in grid
4. Verify counter shows "3/4 images"
5. Click × on one image to remove it
6. Verify counter updates to "2/4 images"
7. Click "+" to add another image
8. Verify counter shows "3/4 images"
9. Fill product details and submit
10. ✅ Product should be created with 3 images

#### Test Case 3: Maximum Limit (4 images)
1. Click "➕ Add Product"
2. Select 4 images
3. Verify counter shows "4/4 images"
4. Verify "+" button disappears (no more can be added)
5. Try to add 5th image - should show alert "Maximum 4 images allowed"
6. ✅ Limit enforced correctly

#### Test Case 4: Minimum Requirement
1. Click "➕ Add Product"
2. Don't select any image
3. Fill other details and click "Add"
4. Verify alert: "Please add at least one image!"
5. ✅ Minimum requirement enforced

### Step 4: Test Viewing Products with Multiple Images

#### Test Case 5: Product Card Display
1. Go to dashboard
2. Find a product with multiple images
3. Verify product card shows:
   - First image displayed
   - Badge showing "📷 X" (where X is image count)
4. ✅ Multi-image indicator visible

#### Test Case 6: Image Carousel in Detail View
1. Click "Details" on a product with multiple images
2. Verify carousel appears with:
   - Main image display area
   - Previous (◄) and Next (►) navigation buttons
   - Thumbnail strip at bottom
   - First thumbnail highlighted
3. Click Next button (►)
4. Verify image changes and second thumbnail highlights
5. Click a thumbnail directly
6. Verify main image updates to clicked thumbnail
7. Click Previous button (◄)
8. Verify navigation works in reverse
9. ✅ Carousel works correctly

#### Test Case 7: Single Image Product (No Carousel)
1. Click "Details" on a product with only 1 image
2. Verify single image displays without carousel controls
3. ✅ Single image display correct

### Step 5: Test Editing Product Images

#### Test Case 8: Edit Images from My Products
1. Go to "📦 My Products" page
2. Find a product you own
3. Verify "🖼️ Edit Images" button appears
4. Click "🖼️ Edit Images"
5. Verify modal opens showing current images in grid
6. Verify counter shows correct count (e.g., "2/4 images")
7. ✅ Edit modal opens correctly

#### Test Case 9: Add Images While Editing
1. In edit modal, click "+" to add new image
2. Select an image
3. Verify new image appears in grid
4. Verify counter updates
5. Click "Save Changes"
6. Verify modal closes and product reloads
7. Click "🖼️ Edit Images" again
8. Verify new image is saved
9. ✅ Adding images works

#### Test Case 10: Remove Images While Editing
1. Open edit modal for product with 3+ images
2. Click × on one image
3. Verify image removed from grid
4. Verify counter updates
5. Click "Save Changes"
6. Verify changes saved
7. ✅ Removing images works

#### Test Case 11: Cannot Remove Last Image
1. Open edit modal for product with only 1 image
2. Try to click × on the image
3. Verify alert: "At least one image is required"
4. Verify image not removed
5. ✅ Minimum 1 image enforced

#### Test Case 12: Maximum Limit While Editing
1. Open edit modal for product with 2 images
2. Try to add 3 more images (total would be 5)
3. Verify alert: "Maximum 4 images allowed"
4. Verify only allowed images added
5. ✅ Maximum limit enforced

### Step 6: Test in Other Views

#### Test Case 13: Wishlist View
1. Add a multi-image product to wishlist
2. Go to "❤️ My Wishlist"
3. Verify product shows first image
4. Verify badge shows "📷 X" for image count
5. ✅ Wishlist displays correctly

#### Test Case 14: Admin View (if you have admin access)
1. Login with admin email (23ucs047@anjaconline.org)
2. Go to admin panel
3. Verify products show first image
4. Verify badge shows "📷 X" for multi-image products
5. ✅ Admin view displays correctly

### Step 7: Test Backward Compatibility

#### Test Case 15: Old Products Still Work
1. If you have products created before this update
2. Verify they still display correctly
3. Verify they show as single image (no count badge)
4. Verify you can edit them and add more images
5. ✅ Backward compatibility maintained

## Expected Results Summary

✅ **All test cases should pass with:**
- Smooth image upload experience
- Clear visual feedback (previews, counters, badges)
- Proper validation (1-4 images enforced)
- Working carousel navigation
- Successful image editing
- Responsive design on mobile/desktop
- No errors in browser console
- No backend errors in terminal

## Common Issues & Solutions

### Issue 1: Images not uploading
- **Check**: File size (very large images may cause issues)
- **Solution**: Use smaller images or implement compression

### Issue 2: Carousel not working
- **Check**: Browser console for JavaScript errors
- **Solution**: Ensure all carousel functions are defined

### Issue 3: Database error on first run
- **Check**: `images_json` column exists
- **Solution**: Restart app to trigger auto-migration

### Issue 4: Old products not showing
- **Check**: Backend returns both `img` and `images` fields
- **Solution**: Verify `to_dict()` method handles null `images_json`

## Performance Testing

### Test with Large Images
1. Upload 4 high-resolution images (2-3 MB each)
2. Verify upload completes (may take a few seconds)
3. Verify images display correctly
4. Note: Consider adding image compression for production

### Test with Many Products
1. Create 20+ products with multiple images
2. Verify dashboard loads smoothly
3. Verify scrolling is smooth
4. Note: Consider pagination for production

## Browser Testing
Test on:
- ✅ Chrome/Edge (Chromium)
- ✅ Firefox
- ✅ Safari (if available)
- ✅ Mobile browsers (Chrome Mobile, Safari iOS)

## Final Checklist
- [ ] Can add 1-4 images per product
- [ ] Cannot add 0 or 5+ images
- [ ] Image previews work correctly
- [ ] Can remove individual images
- [ ] Carousel navigation works
- [ ] Edit images modal works
- [ ] All views show correct image count
- [ ] Backward compatibility maintained
- [ ] No console errors
- [ ] Responsive on mobile
- [ ] Admin panel works correctly

## Report Issues
If you find any bugs, note:
1. What you were doing
2. What you expected
3. What actually happened
4. Browser and version
5. Any console errors
