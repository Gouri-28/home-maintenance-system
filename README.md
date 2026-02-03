# 🏠 Home Maintenance & Service Booking System

A complete full-stack application for booking home maintenance services with role-based access control.

## 🎯 Features

### ✅ Core Features Implemented

1. **User Authentication**
   - Register with role selection (customer, provider, admin)
   - Login with JWT token authentication
   - Password hashing with bcrypt
   - Role-based access control

2. **Service Management**
   - Admin can create, update, and delete services
   - List all available services
   - Service details: name, description, price

3. **Booking System** (MOST IMPORTANT)
   - Book services with date & time
   - Prevent overlapping bookings
   - Booking status workflow:
     - BOOKED → IN_PROGRESS → COMPLETED
     - Can be CANCELLED at any time
   - View bookings by role:
     - Customers see their bookings
     - Providers see their assigned bookings
     - Admins see all bookings

4. **Slot Validation & Availability**
   - Start time must be before end time
   - No overlapping bookings for same provider
   - Future dates only (no past bookings)
   - Real-time availability checking

5. **Simple UI**
   - Login & Registration pages
   - Customer dashboard (browse services, book, view bookings)
   - Admin dashboard (manage services, view all bookings)
   - Provider dashboard (view assigned bookings)
   - No frontend framework - vanilla HTML/CSS/JS

## 🛠️ Tech Stack

- **Backend**: FastAPI (Python)
- **Database**: PostgreSQL
- **ORM**: SQLAlchemy
- **Authentication**: JWT (python-jose) + bcrypt (passlib)
- **Frontend**: HTML, CSS, JavaScript (Vanilla)

## 📁 Project Structure

```
home-maintenance-system/
├── main.py                 # FastAPI application & routes
├── models.py              # SQLAlchemy models
├── schemas.py             # Pydantic schemas
├── database.py            # Database configuration
├── crud.py                # CRUD operations
├── auth.py                # Authentication utilities
├── init_db.py             # Database initialization script
├── requirements.txt       # Python dependencies
├── README.md              # Documentation
└── frontend/              # Frontend files
    ├── login.html
    ├── register.html
    ├── customer-dashboard.html
    └── admin-dashboard.html
```

## 🚀 Setup Instructions

### Prerequisites
- Python 3.8+
- PostgreSQL 12+
- pip

### 1. Install PostgreSQL

**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install postgresql postgresql-contrib
sudo systemctl start postgresql
```

**macOS:**
```bash
brew install postgresql
brew services start postgresql
```

**Windows:**
Download from https://www.postgresql.org/download/windows/

### 2. Create Database

```bash
# Login to PostgreSQL
sudo -u postgres psql

# Create database and user
CREATE DATABASE maintenance_db;
CREATE USER postgres WITH PASSWORD 'postgres';
GRANT ALL PRIVILEGES ON DATABASE maintenance_db TO postgres;
\q
```

### 3. Install Python Dependencies

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Linux/Mac:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 4. Configure Database Connection

Edit `database.py` if needed:
```python
DATABASE_URL = "postgresql://postgres:postgres@localhost:5432/maintenance_db"
```

### 5. Initialize Database

```bash
python init_db.py
```

This will:
- Create all tables
- Create default admin user
- Create sample customer and provider
- Add 6 default services (Plumbing, Electrical, AC Repair, etc.)

### 6. Run the Application

```bash
# Start FastAPI server
python main.py

# Or using uvicorn directly
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 7. Access the Application

- **API Documentation**: http://localhost:8000/docs
- **Frontend**: Open `frontend/login.html` in your browser

## 👤 Default Credentials

### Admin Account
- **Email**: admin@maintenance.com
- **Password**: admin123

### Customer Account
- **Email**: john@example.com
- **Password**: password123

### Provider Account
- **Email**: mike@example.com
- **Password**: password123

## 📚 API Endpoints

### Authentication
```
POST   /api/auth/register     - Register new user
POST   /api/auth/login        - Login and get JWT token
GET    /api/auth/me           - Get current user info
```

### Services (Admin only for create/update/delete)
```
GET    /api/services          - List all services
GET    /api/services/{id}     - Get service by ID
POST   /api/services          - Create service (admin only)
PUT    /api/services/{id}     - Update service (admin only)
DELETE /api/services/{id}     - Delete service (admin only)
```

### Bookings
```
GET    /api/bookings                    - List bookings (filtered by role)
GET    /api/bookings/{id}               - Get booking by ID
POST   /api/bookings                    - Create new booking
PATCH  /api/bookings/{id}/status        - Update booking status
GET    /api/bookings/check-availability - Check time slot availability
```

### Users
```
GET    /api/users/providers     - List all service providers
```

## 🔑 Key Features Explained

### 1. Overlap Prevention Logic

The system prevents double-booking using this logic:
```python
# Two bookings overlap if:
# - New booking starts before existing ends
# - AND new booking ends after existing starts
overlap = (start_time < existing.end_time) AND (end_time > existing.start_time)
```

Example:
```
Existing Booking: 10:00 AM - 12:00 PM
New Booking:      11:00 AM - 1:00 PM   ❌ OVERLAP - REJECTED
New Booking:      12:00 PM - 2:00 PM   ✅ NO OVERLAP - ALLOWED
```

### 2. Booking Status Workflow

```
BOOKED → User creates booking
  ↓
IN_PROGRESS → Service provider starts work
  ↓
COMPLETED → Service finished
```

Any status can be changed to CANCELLED.

### 3. Role-Based Access

- **Customer**: Can browse services, create bookings, view own bookings
- **Provider**: Can view assigned bookings, update status
- **Admin**: Full access to all features, manage services

## 🧪 Testing the System

### Test Scenario 1: Complete Booking Flow
1. Register as customer
2. Login with customer account
3. Browse services
4. Book a service (e.g., Plumbing for tomorrow 10 AM - 12 PM)
5. View your bookings
6. Try to book the same time slot again → Should fail (overlap)

### Test Scenario 2: Admin Management
1. Login as admin
2. Add new service (e.g., "Gardening" at $40/hour)
3. View all bookings from all customers
4. Update or delete services

### Test Scenario 3: Validation Tests
1. Try to book past dates → Should fail
2. Try to book with end_time before start_time → Should fail
3. Try overlapping bookings → Should fail

## 📊 Database Schema

### Users Table
- id (PK)
- username (unique)
- email (unique)
- password (hashed)
- role (customer/provider/admin)
- created_at

### Services Table
- id (PK)
- name
- description
- price
- created_at

### Bookings Table
- id (PK)
- customer_id (FK → users)
- service_id (FK → services)
- provider_id (FK → users, nullable)
- start_time
- end_time
- status (BOOKED/IN_PROGRESS/COMPLETED/CANCELLED)
- address
- notes
- created_at

## 🎨 UI Features

- Clean, modern gradient design
- Responsive layout
- Real-time form validation
- Role-based dashboard views
- Status badges with colors
- Modal dialogs for forms
- Error and success messages

## 🔒 Security Features

- Password hashing with bcrypt
- JWT token authentication
- Role-based authorization
- SQL injection prevention (SQLAlchemy ORM)
- Input validation (Pydantic)

## 🐛 Troubleshooting

### Database Connection Error
```bash
# Check PostgreSQL is running
sudo systemctl status postgresql

# Verify database exists
sudo -u postgres psql -l

# Check credentials in database.py
```

### Port Already in Use
```bash
# Kill process on port 8000
lsof -ti:8000 | xargs kill -9

# Or use different port
uvicorn main:app --port 8001
```

### CORS Error in Frontend
Make sure API is running and CORS is enabled (already configured in main.py)

## 📝 Interview Tips

### When Explaining This Project:

1. **Start with the problem**: "Users need a system to book home maintenance services"

2. **Highlight key technical decisions**:
   - Why PostgreSQL: Robust, ACID compliant, good for production
   - Why FastAPI: Modern, fast, automatic API docs, async support
   - Why SQLAlchemy: Type-safe, prevents SQL injection

3. **Emphasize the overlap prevention logic**: This shows understanding of real-world constraints

4. **Discuss the booking status workflow**: Shows understanding of business logic

5. **Mention role-based access control**: Security awareness

### Demo Flow:
1. Show API docs at /docs
2. Register new user
3. Login and get token
4. Create booking (show in Postman/Thunder Client)
5. Try overlapping booking (show validation)
6. Show admin features

## 🚀 Future Enhancements

- [ ] Email notifications
- [ ] Payment integration
- [ ] Review and rating system
- [ ] Provider availability calendar
- [ ] Service categories
- [ ] Image uploads for services
- [ ] Real-time chat between customer and provider
- [ ] Mobile app (React Native)
- [ ] Analytics dashboard

## 📄 License

This project is created for educational and interview purposes.

## 🤝 Contributing

Feel free to fork and enhance this project!

---

**Created by**: Your Name  
**Date**: January 2026  
**Purpose**: Full-stack interview project demonstrating FastAPI + PostgreSQL + SQLAlchemy
