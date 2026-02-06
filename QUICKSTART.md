# Quick Start Guide

## Setup Steps (Windows)

### 1. Database Setup
```powershell
# Start PostgreSQL and create database
psql -U postgres
CREATE DATABASE plumber_booking;
\q
```

### 2. Backend Setup
```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
# Edit .env with your database credentials
python init_db.py
# Type 'yes' to confirm

# Create admin user for login
python create_admin.py
# Use default credentials or create custom ones
```

### 3. Frontend Setup
```powershell
cd frontend
npm install
```

### 4. Run Application

**Terminal 1 - Backend:**
```powershell
cd backend
.\venv\Scripts\Activate.ps1
python app.py
```

**Terminal 2 - Frontend:**
```powershell
cd frontend
npm start
```

### 5. Access Application
- **Client Interface**: http://localhost:3000 (Login/Register required)
- **Admin Panel**: http://localhost:3000 (Click "Admin Panel")
- **API**: http://localhost:5000/api/health

### 6. First Time Setup

1. **Register as Client:**
   - Open http://localhost:3000
   - You'll see the Client Login page
   - Click "Register here" to create an account
   - Fill in:
     - First Name
     - Last Name  
     - Email
     - Phone
     - Password (min 6 characters)
     - Address (optional)
   - Click "Create Account"

2. **Login to Admin Panel:**
   - Click "Admin Panel" button
   - Login with credentials created in setup:
     - **Username**: admin (default)
     - **Password**: admin123 (default)

2. **Login to Admin Panel:**
   - Click "Admin Panel" button
   - Login with credentials created in setup:
     - **Username**: admin (default)
     - **Password**: admin123 (default)

3. **Create Admin Schedule:**
   - After login, navigate to "Manage Schedule"
   - Set working hours (e.g., 09:00 - 17:00)
   - Set slot duration (e.g., 30 minutes)
   - Click "Create Schedule"

4. **Test Booking:**
   - Logout from Admin Panel
   - Login with your client credentials
   - Switch to "Book Appointment"
   - Select a date
   - Choose a time slot
   - Fill in your details
   - Click "Confirm Booking"

5  - Click "Confirm Booking"

4. **View Bookings:**
   - Return to Admin Panel
   - Click "View Appointments"
   - See your test booking

## Common Commands

### Backend
```powershell
# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Run server
python app.py

# Reset database
python init_db.py

# Create initial admin (first time setup)
python create_admin.py

# Manage admin users (add/update/delete)
python manage_admins.py

# Deactivate virtual environment
deactivate
```

### Frontend
```powershell
# Install dependencies
npm install

# Start development server
npm start

# Build for production
# Build for production
npm run build
```

## Default Credentials
- **Admin Username**: `admin` (change via `create_admin.py`)
- **Admin Password**: `admin123` (change via `create_admin.py`)
- **Client Accounts**: Users must register via the registration page

## Authentication
The system uses JWT-based authentication:
- **Admin tokens:** Valid for 24 hours (for admin panel access)
- **Client tokens:** Valid for 30 days (for booking appointments)
- Tokens stored in browser localStorage
- Automatically refreshed on page reload
- Clients must be logged in to make appointments
- See [CLIENT_REGISTRATION_IMPLEMENTATION.md](CLIENT_REGISTRATION_IMPLEMENTATION.md) for details

## Troubleshooting

**Can't connect to database:**
- Check PostgreSQL is running
- Verify DATABASE_URL in backend\.env

**Backend won't start:**
- Activate virtual environment
- Check all dependencies installed: `pip install -r requirements.txt`

**Frontend won't start:**
- Delete node_modules: `rm -r node_modules`
- Reinstall: `npm install`

**No available slots:**
- Create a schedule in Admin Panel first
- Check effective_from date is not in the future

**Forgot admin password:**
- Run `python manage_admins.py` and select option 3 to change password
- Or create a new admin with `python create_admin.py`
- Or use SQL: See [admin_management.sql](backend/admin_management.sql)

**Add more admins:**
- Run `python manage_admins.py` and select option 2
- Enter new username and password
- New admin can login immediately
- Or use SQL scripts: See [admin_management.sql](backend/admin_management.sql)

## Project Structure
```
SimplePlumberBooking/
├── backend/          # Flask API
│   ├── app.py       # Main application
│   ├── models.py    # Database models
│   └── services.py  # Business logic
├── frontend/        # React UI
│   └── src/
│       ├── components/
│       │   ├── ClientBooking.js
│       │   └── AdminPanel.js
│       └── App.js
└── README.md        # Full documentation
```

For detailed documentation, see [README.md](README.md)
