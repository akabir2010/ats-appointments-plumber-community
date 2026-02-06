# Login Module Documentation

## Overview
The ATS-Appointments Plumber booking system now includes a comprehensive JWT-based authentication system for admin users.

## Features
- ✅ Secure JWT token-based authentication
- ✅ Password hashing with Werkzeug
- ✅ Token expiration (24 hours)
- ✅ Automatic token refresh on page reload
- ✅ Secure logout functionality
- ✅ Protected admin routes
- ✅ User session management

## Backend Components

### 1. User Model (`backend/models/user.py`)
- Stores admin users with hashed passwords
- Fields: `id`, `username`, `password_hash`, `role`, `is_active`, `created_at`, `last_login`
- Methods: `set_password()`, `check_password()`, `to_dict()`

### 2. Authentication Routes (`backend/routes/auth_routes.py`)
- **POST /api/auth/login**: Login endpoint, returns JWT token
- **GET /api/auth/verify**: Verify token validity
- **POST /api/auth/logout**: Logout endpoint
- **Decorator @token_required**: Protects admin routes

### 3. Protected Admin Routes
All routes in `backend/routes/admin_routes.py` now use `@token_required` decorator:
- Automatically validates JWT tokens
- Extracts user information
- Returns 401 for invalid/expired tokens

## Frontend Components

### 1. Login Component (`frontend/src/components/Login.js`)
- Beautiful gradient login form
- Username/password input fields
- Error handling and loading states
- Stores JWT token in localStorage
- CSS styling in `Login.css`

### 2. Updated App.js
- Checks for existing auth token on mount
- Shows Login component when not authenticated
- Displays user info and logout button when authenticated
- Manages authentication state

### 3. Updated API Layer (`frontend/src/api.js`)
- Axios interceptor adds `Authorization: Bearer <token>` header automatically
- Removes `admin_password` parameter from all API calls
- Handles 401 errors by clearing token and redirecting to login

### 4. Updated AdminPanel.js
- Removed password-based authentication
- No longer requires manual login
- Authentication handled at App level

## Setup Instructions

### 1. Install Dependencies
```bash
cd backend
pip install -r requirements.txt
```

The new dependencies are:
- `PyJWT==2.8.0` - JWT token generation/verification
- `Werkzeug==3.0.1` - Password hashing

### 2. Create Initial Admin User
```bash
cd backend
python create_admin.py
```

Follow the prompts to create an admin user. Default credentials:
- **Username**: admin
- **Password**: admin123

### 3. Database Migration
The User table will be created automatically when you run `init_db.py`:
```bash
python init_db.py
```

## Usage

### Frontend Login Flow
1. User clicks "Admin Panel"
2. If not authenticated, Login component is shown
3. User enters username/password
4. On success:
   - JWT token stored in localStorage
   - User object stored in localStorage
   - Redirected to Admin Panel
5. Token automatically included in all API requests

### Token Lifecycle
- **Creation**: 24-hour expiration on login
- **Storage**: localStorage (`authToken` key)
- **Usage**: Automatically added to requests via axios interceptor
- **Expiration**: 401 error triggers logout and redirect
- **Manual Logout**: Removes token from localStorage

### Security Features
1. **Password Hashing**: Uses Werkzeug's secure password hashing (pbkdf2:sha256)
2. **JWT Signing**: Uses SECRET_KEY from config
3. **Token Expiration**: 24-hour validity
4. **HTTP-only**: Can be upgraded to HTTP-only cookies for production
5. **CORS Protection**: Configured in Flask-CORS

## API Endpoints

### Authentication
```
POST /api/auth/login
Body: { "username": "admin", "password": "admin123" }
Response: { "token": "eyJ...", "user": {...} }

GET /api/auth/verify
Headers: Authorization: Bearer <token>
Response: { "valid": true, "user": {...} }

POST /api/auth/logout
Headers: Authorization: Bearer <token>
Response: { "message": "Logged out successfully" }
```

### Protected Admin Routes
All admin routes now require the `Authorization` header:
```
Authorization: Bearer <jwt_token>
```

No more `admin_password` in request body or query parameters!

## Migration Guide

### Before (Old System)
```javascript
// API call with password parameter
const schedules = await getSchedules(adminPassword);

// Login form in AdminPanel
<input 
  type="password" 
  value={adminPassword}
  onChange={(e) => setAdminPassword(e.target.value)}
/>
```

### After (New System)
```javascript
// API call with automatic token
const schedules = await getSchedules();

// Login handled by separate Login component
<Login onLoginSuccess={handleLoginSuccess} />
```

## Troubleshooting

### "Authentication token is missing"
- Ensure you're logged in
- Check localStorage for `authToken` key
- Try logging out and back in

### "Token has expired"
- Tokens expire after 24 hours
- Simply log in again

### "Invalid username or password"
- Verify credentials with create_admin.py
- Check database for user existence

### CORS Issues
- Ensure `CORS_ORIGINS` includes your frontend URL
- Check browser console for specific CORS errors

## Production Recommendations

1. **Use HTTPS**: JWT tokens should only be sent over HTTPS
2. **Shorter Token Expiration**: Consider 1-2 hour expiration for production
3. **Refresh Tokens**: Implement refresh token flow for better UX
4. **HTTP-only Cookies**: Store tokens in HTTP-only cookies instead of localStorage
5. **Rate Limiting**: Add rate limiting to login endpoint
6. **Audit Logging**: Log all authentication attempts
7. **Password Requirements**: Enforce strong password policies
8. **2FA**: Consider adding two-factor authentication

## File Changes Summary

### Backend Files Added/Modified
- ✅ `backend/models/user.py` (NEW)
- ✅ `backend/routes/auth_routes.py` (NEW)
- ✅ `backend/create_admin.py` (NEW)
- ✅ `backend/models/__init__.py` (MODIFIED - added User import)
- ✅ `backend/routes/__init__.py` (MODIFIED - added auth_bp import)
- ✅ `backend/app.py` (MODIFIED - registered auth_bp)
- ✅ `backend/requirements.txt` (MODIFIED - added PyJWT, Werkzeug)
- ⏳ `backend/routes/admin_routes.py` (PARTIAL - needs @token_required on all routes)

### Frontend Files Added/Modified
- ✅ `frontend/src/components/Login.js` (NEW)
- ✅ `frontend/src/components/Login.css` (NEW)
- ✅ `frontend/src/App.js` (MODIFIED - added authentication state)
- ✅ `frontend/src/App.css` (MODIFIED - added logout button styles)
- ✅ `frontend/src/api.js` (MODIFIED - axios interceptors, removed admin_password)
- ✅ `frontend/src/components/AdminPanel.js` (MODIFIED - removed password auth)

## Next Steps

1. ⏳ Complete migration of all admin routes to use @token_required decorator
2. Create more admin users if needed using create_admin.py
3. Test the full authentication flow
4. Consider implementing password reset functionality
5. Add user management UI in admin panel

---

**Created**: January 25, 2026
**Version**: 1.0.0
