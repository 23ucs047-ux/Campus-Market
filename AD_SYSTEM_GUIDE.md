# Advertisement System Guide

## Overview
The Campus Market now includes a complete advertisement management system that allows you to generate revenue by displaying sponsored ads to users.

## Features
- **Admin Control**: Full CRUD operations for advertisements
- **Active/Inactive Toggle**: Control which ads are displayed
- **Display Order**: Set priority for ad placement
- **Click Tracking**: Ads can link to external URLs
- **Responsive Design**: Ads look great on all devices
- **Image Support**: Upload banner images up to 5MB

## How to Use

### For Admin

#### 1. Access Ad Management
1. Go to `admin.html`
2. Enter your admin email
3. Select "Manage Ads" from the dropdown menu

#### 2. Add New Advertisement
1. Click the "➕ Add New Advertisement" button
2. Fill in the form:
   - **Title**: Name of the advertisement (required)
   - **Link URL**: Where users go when clicking the ad (optional)
   - **Display Order**: Lower numbers appear first (0 = highest priority)
   - **Image**: Upload a banner image (required, max 5MB)
     - Recommended size: 1200x400px for best results
3. Click "Save"

#### 3. Manage Existing Ads
Each ad card shows:
- Preview image
- Active/Inactive status
- Display order
- Link URL (if set)

Available actions:
- **Activate/Deactivate**: Toggle whether the ad is shown to users
- **Edit**: Update ad details and image
- **Delete**: Permanently remove the ad

#### 4. Best Practices
- Use high-quality images with clear branding
- Keep display order organized (0, 10, 20, etc.) for easy reordering
- Test links before activating ads
- Deactivate expired campaigns instead of deleting them

### For Users
- Ads appear automatically on the Home page (`dash.html`) and My Products page (`product.html`)
- Ads are displayed as banner images below the search bar
- Clicking an ad opens the link in a new tab (if URL is provided)
- Only active ads are shown to users

## Technical Details

### Database Schema
```sql
advertisements table:
- id (INT, Primary Key)
- title (VARCHAR 200)
- image_base64 (TEXT) - Base64 encoded image
- link_url (VARCHAR 500, nullable)
- active (BOOLEAN, default TRUE)
- display_order (INT, default 0)
- created_at (DATETIME)
- updated_at (DATETIME)
```

### API Endpoints

#### Public Endpoint
- `GET /api/ads` - Returns all active ads ordered by display_order

#### Admin Endpoints (requires admin authentication)
- `GET /api/admin/ads?adminEmail=<email>` - List all ads
- `POST /api/admin/ads` - Create new ad
- `PUT /api/admin/ads/<id>` - Update ad
- `DELETE /api/admin/ads/<id>?adminEmail=<email>` - Delete ad
- `PUT /api/admin/ads/<id>/toggle` - Toggle active status

### File Changes
1. **app.py**: Added Advertisement model and API endpoints
2. **admin.html**: Added ad management UI with modal form
3. **dash.html**: Added ad banner display
4. **product.html**: Added ad banner display

## Revenue Generation Tips

1. **Pricing Strategy**
   - Charge based on display duration (per week/month)
   - Offer premium positions (lower display order) at higher rates
   - Bundle deals for multiple ads

2. **Target Audience**
   - Local businesses near campus
   - Student services (tutoring, food delivery)
   - Campus events and clubs
   - Online services targeting students

3. **Ad Specifications for Clients**
   - Image format: JPG, PNG, or WebP
   - Recommended size: 1200x400px
   - File size: Under 5MB
   - Include clear call-to-action in image
   - Provide destination URL

4. **Performance Tracking**
   - Monitor which ads get the most clicks
   - Rotate ads regularly to maintain user interest
   - Use display order to A/B test ad positions

## Troubleshooting

### Ads Not Showing
- Check if ads are marked as "Active" in admin panel
- Verify the image uploaded successfully
- Clear browser cache and refresh

### Image Upload Issues
- Ensure image is under 5MB
- Use common formats (JPG, PNG, WebP)
- Try compressing the image if too large

### Admin Access Issues
- Verify admin email matches the one in `.env` file
- Default admin: `23ucs047@anjaconline.org`

## Future Enhancements
- Click tracking and analytics
- Impression counting
- Scheduled ad campaigns (start/end dates)
- Ad categories/targeting
- Revenue reporting dashboard

## Support
For issues or questions about the ad system, contact the system administrator.
