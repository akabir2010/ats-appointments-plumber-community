# ATS-Appointments Plumber Booking Community Edition

A full-stack web application for managing plumber appointments with real-time availability tracking, schedule management, and client booking functionality.

## 🎯 Features

### Client Features
- View available appointment slots in real-time
- Book appointments with personal information
- Select preferred date and time
- Mobile-friendly interface

### Plumber/Admin Features
- Create and manage work schedules
- Set slot duration and working hours
- Block specific dates (holidays, leave)
- View all upcoming appointments
- Secure admin authentication

## Screenshots

### Booking and Login

[![Booking and login screen](scr0-booking-login.PNG)](scr0-booking-login.PNG)

### Admin Panel

[![Admin panel screen](scr1-admin.PNG)](scr1-admin.PNG)

### User Booking

[![User booking screen](scr2-user-booking.PNG)](scr2-user-booking.PNG)

## 🛠️ Tech Stack

### Backend
- **Framework**: Flask 3.0.0
- **Database**: PostgreSQL
- **ORM**: SQLAlchemy 2.0.23
- **CORS**: Flask-CORS 4.0.0

### Frontend
- **Framework**: React 18.2.0
- **Date Picker**: react-datepicker 4.21.0
- **HTTP Client**: Axios 1.6.0

## 📋 Prerequisites

Before you begin, ensure you have the following installed:
- Python 3.8 or higher
- Node.js 16 or higher
- PostgreSQL 12 or higher
- npm or yarn




## 🚀 Installation & Setup

### 1. Clone or Navigate to Project Directory

```powershell
# Navigate to your project directory
cd path\to\ats-plumber-appointment-community
```

### 2. Database Setup

#### Create PostgreSQL Database
You can use PgAdmin user interface or do commandline like below 

```powershell
# Connect to PostgreSQL
psql -U postgres

# Create database
CREATE DATABASE plumber_booking;

# Exit psql
\q
```

### 3. Backend Setup

```powershell
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Create .env file from example
copy .env.example .env

# Edit .env file with your database credentials
# Update DATABASE_URL, SECRET_KEY, and ADMIN_PASSWORD
```

#### Configure Environment Variables

Edit `backend\.env`:

```env
DATABASE_URL=postgresql://postgres:your_password@localhost:5432/plumber_booking
SECRET_KEY=your-secret-key-change-this
ADMIN_PASSWORD=admin123
FLASK_ENV=development
```

#### Initialize Database

```powershell
# Run database initialization script
python init_db.py
# Type 'yes' when prompted to confirm
```

# Create admin user for login
python create_admin.py


### 4. Frontend Setup

```powershell
# Open new terminal and navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Verify .env file exists with correct API URL
# frontend\.env should contain:
# REACT_APP_API_URL=http://localhost:5000/api
```

## 🎬 Running the Application

### Start Backend Server

```powershell
# In backend directory (with virtual environment activated)
cd backend
.\venv\Scripts\Activate.ps1
python app.py
```

Backend will run on: http://localhost:5000

### Start Frontend Development Server

```powershell
# In new terminal, navigate to frontend directory
cd frontend
npm start
```

Frontend will run on: http://localhost:3000








## 📱 Usage Guide

### For Clients

1. Open http://localhost:3000
2. Click "Book Appointment"
3. Select a date from the calendar
4. Choose an available time slot
5. Fill in your contact information:
   - Full Name
   - Phone Number
   - Email
   - Address
6. Click "Confirm Booking"

### For Plumber/Admin

1. Open http://localhost:3000
2. Click "Admin Panel"
3. Enter admin password (default: `admin123`)
4. Choose from three tabs:

#### Manage Schedule
- Set start time and end time
- Define slot duration (in minutes)
- Set effective from date
- Click "Create Schedule"

#### Block Dates
- Select date to block
- Add reason (optional)
- Click "Block Date"

#### View Appointments
- See all upcoming appointments
- View client details
- Check appointment status

## 🔌 API Endpoints

### Client Endpoints

#### Get Available Slots
```
GET /api/availability?date=YYYY-MM-DD
```

#### Create Booking
```
POST /api/bookings
Body: {
  "full_name": "John Doe",
  "phone": "5551234567",
  "email": "john@mail.com",
  "address": "123 Main Street",
  "appointment_date": "2026-01-26",
  "appointment_time": "10:30"
}
```

### Admin Endpoints

#### Create Schedule
```
POST /api/admin/schedule
Body: {
  "start_time": "10:00",
  "end_time": "18:00",
  "slot_duration": 30,
  "effective_from": "2026-01-25",
  "admin_password": "admin123"
}
```

#### Block Date
```
POST /api/admin/block-date
Body: {
  "blocked_date": "2026-01-28",
  "reason": "Holiday",
  "admin_password": "admin123"
}
```

#### Get Appointments
```
GET /api/admin/appointments?admin_password=admin123
```

#### Unblock Date
```
DELETE /api/admin/unblock-date/YYYY-MM-DD?admin_password=admin123
```

## 🗃️ Database Schema

### plumber_schedule
- `id`: Primary key
- `start_time`: Working day start time
- `end_time`: Working day end time
- `slot_duration`: Appointment duration in minutes
- `effective_from`: Date when schedule becomes active
- `is_active`: Boolean flag
- `created_at`: Timestamp

### clients
- `id`: Primary key
- `full_name`: Client's full name
- `phone`: Phone number
- `email`: Email address
- `address`: Physical address
- `created_at`: Timestamp

### appointments
- `id`: Primary key
- `client_id`: Foreign key to clients
- `appointment_date`: Date of appointment
- `appointment_time`: Time of appointment
- `duration`: Duration in minutes
- `status`: Booking status (default: BOOKED)
- `created_at`: Timestamp
- **Constraint**: Unique combination of date and time

### blocked_dates
- `id`: Primary key
- `blocked_date`: Date to block (unique)
- `reason`: Reason for blocking

## 🔒 Security Considerations

### Current Implementation
- Simple password-based admin authentication
- CORS enabled for localhost development
- PostgreSQL parameterized queries (SQLAlchemy)

### Production Recommendations
1. **Change default admin password** in `.env`
2. **Use strong SECRET_KEY** for Flask sessions
3. **Implement JWT authentication** for admin endpoints
4. **Add HTTPS** for production deployment
5. **Use environment-specific CORS** origins
6. **Add rate limiting** to prevent abuse
7. **Implement input validation** and sanitization
8. **Use secure database credentials**

## 🚢 Deployment

### Backend Deployment Options

**Render / Railway / Heroku**
1. Create PostgreSQL database
2. Set environment variables
3. Deploy Flask application
4. Run `python init_db.py`

**AWS EC2**
1. Set up EC2 instance
2. Install PostgreSQL
3. Install Python and dependencies
4. Configure nginx/Apache as reverse proxy
5. Use gunicorn for production WSGI server

### Frontend Deployment Options

**Vercel / Netlify**
1. Build React app: `npm run build`
2. Deploy build folder
3. Set `REACT_APP_API_URL` environment variable

**Static Hosting**
1. Run `npm run build`
2. Upload `build/` folder to any static host
3. Configure API URL

## 📝 Project Structure

```
ats-plumber-appointment-community/
├── backend/
│   ├── app.py                  # Main Flask application
│   ├── config.py               # Configuration settings
│   ├── database.py             # Database connection
│   ├── models.py               # SQLAlchemy models
│   ├── services.py             # Business logic
│   ├── init_db.py              # Database initialization
│   ├── requirements.txt        # Python dependencies
│   └── .env                    # Environment variables
│
└── frontend/
    ├── public/
    │   └── index.html          # HTML template
    ├── src/
    │   ├── components/
    │   │   ├── ClientBooking.js    # Client booking component
    │   │   └── AdminPanel.js       # Admin panel component
    │   ├── App.js              # Main React component
    │   ├── App.css             # Styling
    │   ├── api.js              # API service
    │   └── index.js            # React entry point
    ├── package.json            # Node dependencies
    └── .env                    # Environment variables
```

## 🧪 Testing the Application

### Test Client Booking Flow

1. **Create a Schedule** (Admin Panel)
   - Start Time: 09:00
   - End Time: 17:00
   - Slot Duration: 30 minutes
   - Effective From: Today's date

2. **Book an Appointment** (Client View)
   - Select tomorrow's date
   - Choose any available slot
   - Fill in client details
   - Confirm booking

3. **View Appointments** (Admin Panel)
   - Check that your booking appears in the list

### Test Date Blocking

1. Go to Admin Panel → Block Dates
2. Select a future date
3. Add reason: "Holiday"
4. Try booking that date as a client
5. Verify no slots are available

## 🐛 Troubleshooting

### Backend Issues

**Database Connection Error**
```
Check PostgreSQL is running:
services.msc → PostgreSQL service

Verify DATABASE_URL in .env file
Test connection: psql -U postgres -d plumber_booking
```

**Import Error: No module named 'flask'**
```
Ensure virtual environment is activated:
.\venv\Scripts\Activate.ps1

Reinstall dependencies:
pip install -r requirements.txt
```

**Table doesn't exist**
```
Run database initialization:
python init_db.py
```

### Frontend Issues

**Cannot connect to backend**
```
Verify backend is running on port 5000
Check REACT_APP_API_URL in frontend\.env
Check CORS settings in backend\config.py
```

**Module not found**
```
Delete node_modules and reinstall:
rm -r node_modules
npm install
```

## 🔄 Future Enhancements

### Phase 2 Features
- [ ] Weekend-specific schedules
- [ ] Break time during the day
- [ ] SMS/Email notifications
- [ ] Payment integration
- [ ] Cancel/reschedule bookings
- [ ] Google Calendar integration
- [ ] Multi-plumber support
- [ ] Client login and booking history
- [ ] Reviews and ratings
- [ ] Service type selection

## 📄 License

This project is open-source and available for educational purposes.

## 👥 Support

For issues or questions:
1. Check the Troubleshooting section
2. Review API documentation
3. Verify database schema
4. Check application logs

## 🎓 Learning Resources

- [Flask Documentation](https://flask.palletsprojects.com/)
- [React Documentation](https://react.dev/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)

---

**Built with ❤️ for ATS Student Projects**
