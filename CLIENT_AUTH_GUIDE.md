# Client Authentication User Guide

## 🎉 New Feature: Client Login Required

The SimplePlumberBooking application now requires clients to register and login before making appointments.

## Getting Started

### For New Users

1. **Open the Application**
   - Navigate to http://localhost:3000
   - You'll see the Client Login page

2. **Register an Account**
   - Click "Register here" at the bottom
   - Fill in the registration form:
     - ✅ **First Name** (required)
     - ✅ **Last Name** (required)
     - ✅ **Email** (required, must be unique)
     - ✅ **Phone** (required)
     - ✅ **Password** (required, minimum 6 characters)
     - ✅ **Confirm Password** (required, must match)
     - ⭕ **Address** (optional)
   - Click "Create Account"
   - You'll be automatically logged in and redirected to booking page

3. **Make Your First Booking**
   - Select a date from the calendar
   - Choose an available time slot
   - Your name, email, and phone will be pre-filled from your profile
   - Fill in any additional details
   - Click "Confirm Booking"

### For Returning Users

1. **Login**
   - Go to http://localhost:3000
   - Enter your email and password
   - Click "Login"
   - You'll be redirected to the booking page

2. **Book Appointment**
   - Click "Book Appointment" if not already there
   - Follow the booking process

3. **Logout**
   - Click the "Logout" button in the header
   - You'll be redirected to the login page

## User Interface Navigation

### Client View
- **Login Page** → First page you see
- **Registration Page** → Click "Register here" from login
- **Booking Page** → Available after login

### Admin View
- Click "Admin Panel" button → Requires admin login
- Admin credentials are separate from client credentials

## Features

### Secure Authentication
- 🔐 Passwords are encrypted using industry-standard hashing
- 🎫 JWT tokens for session management (30-day validity)
- 🔒 Protected routes - can't access booking without login

### User Experience
- ✨ Beautiful gradient design
- 📱 Responsive layout for mobile and desktop
- ⚡ Fast and smooth transitions
- 💬 Clear error messages and validation

### Data Privacy
- Your personal information is stored securely
- Passwords are never stored in plain text
- Each user has their own private account

## Troubleshooting

**Can't register with email:**
- Check if you've already registered with this email
- Try the "Login" page instead

**Forgot password:**
- Contact the administrator (password reset feature coming soon)

**Can't see booking page:**
- Make sure you're logged in
- Check for "Logout" button in header
- If not logged in, you'll see the login page

**Token expired:**
- Your session is valid for 30 days
- After that, you'll need to login again
- Simply login with your credentials

## API Endpoints (For Developers)

```javascript
// Register
POST /api/client/register
Body: {
  email, password, first_name, last_name, phone, address (optional)
}

// Login
POST /api/client/login
Body: {
  email, password
}

// Get Profile (requires token)
GET /api/client/profile
Headers: {
  Authorization: "Bearer <token>"
}
```

## Benefits of Client Accounts

✅ **For Clients:**
- Track your booking history (coming soon)
- Faster checkout - pre-filled information
- Manage your profile
- Receive booking confirmations

✅ **For Business:**
- Build customer database
- Better customer relationship management
- Analytics and insights
- Email marketing capabilities (future)

## What Changed?

### Before
- Anyone could book without creating an account
- Guest bookings with manual information entry every time

### Now
- Registration required before first booking
- Secure login system
- Profile information saved for future bookings
- Better user management

## Notes

- Your JWT token is stored in browser localStorage
- Token automatically refreshed on page reload
- Logging out clears your session
- Each client has a unique account tied to their email
- Admin accounts are separate from client accounts

---

**Need Help?** Contact the administrator or check the main README.md for more information.
