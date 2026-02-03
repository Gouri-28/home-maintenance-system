from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List
import models
import schemas
import crud
from database import engine, get_db
from auth import create_access_token, verify_token, get_password_hash, verify_password
from datetime import datetime, timezone

# Create database tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Home Maintenance & Service Booking System")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

security = HTTPBearer()

# Dependency to get current user
def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security), db: Session = Depends(get_db)):
    token = credentials.credentials
    payload = verify_token(token)
    if payload is None:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    
    user = crud.get_user_by_id(db, user_id=payload.get("user_id"))
    if user is None:
        raise HTTPException(status_code=401, detail="User not found")
    return user

# Dependency to check admin role
def get_admin_user(current_user: models.User = Depends(get_current_user)):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    return current_user


# ==================== AUTHENTICATION ENDPOINTS ====================

@app.post("/api/auth/register", response_model=schemas.UserResponse, status_code=status.HTTP_201_CREATED)
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    """Register a new user"""
    # Check if user already exists
    if crud.get_user_by_email(db, email=user.email):
        raise HTTPException(status_code=400, detail="Email already registered")
    if crud.get_user_by_username(db, username=user.username):
        raise HTTPException(status_code=400, detail="Username already taken")
    
    # Create new user
    db_user = crud.create_user(db, user)
    return db_user


@app.post("/api/auth/login", response_model=schemas.Token)
def login(login_data: schemas.UserLogin, db: Session = Depends(get_db)):
    """Login and get access token"""
    user = crud.get_user_by_email(db, email=login_data.email)
    
    if not user or not verify_password(login_data.password, user.password):
        raise HTTPException(status_code=401, detail="Incorrect email or password")
    
    # Create access token
    access_token = create_access_token(data={"user_id": user.id, "role": user.role})
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": user
    }


@app.get("/api/auth/me", response_model=schemas.UserResponse)
def get_current_user_info(current_user: models.User = Depends(get_current_user)):
    """Get current user information"""
    return current_user


# ==================== SERVICE MANAGEMENT ENDPOINTS ====================

@app.post("/api/services", response_model=schemas.ServiceResponse, status_code=status.HTTP_201_CREATED)
def create_service(
    service: schemas.ServiceCreate,
    db: Session = Depends(get_db),
    admin: models.User = Depends(get_admin_user)
):
    """Create a new service (Admin only)"""
    return crud.create_service(db, service)


@app.get("/api/services", response_model=List[schemas.ServiceResponse])
def list_services(db: Session = Depends(get_db)):
    """Get all available services"""
    return crud.get_all_services(db)


@app.get("/api/services/{service_id}", response_model=schemas.ServiceResponse)
def get_service(service_id: int, db: Session = Depends(get_db)):
    """Get a specific service by ID"""
    service = crud.get_service(db, service_id)
    if not service:
        raise HTTPException(status_code=404, detail="Service not found")
    return service


@app.put("/api/services/{service_id}", response_model=schemas.ServiceResponse)
def update_service(
    service_id: int,
    service: schemas.ServiceUpdate,
    db: Session = Depends(get_db),
    admin: models.User = Depends(get_admin_user)
):
    """Update a service (Admin only)"""
    db_service = crud.update_service(db, service_id, service)
    if not db_service:
        raise HTTPException(status_code=404, detail="Service not found")
    return db_service


@app.delete("/api/services/{service_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_service(
    service_id: int,
    db: Session = Depends(get_db),
    admin: models.User = Depends(get_admin_user)
):
    """Delete a service (Admin only)"""
    if not crud.delete_service(db, service_id):
        raise HTTPException(status_code=404, detail="Service not found")
    return None


# ==================== BOOKING ENDPOINTS ====================

def _normalize_datetime(value: datetime) -> datetime:
    """Normalize datetimes to naive UTC for consistent comparisons/storage."""
    if value.tzinfo:
        return value.astimezone(timezone.utc).replace(tzinfo=None)
    return value


@app.post("/api/bookings", response_model=schemas.BookingResponse, status_code=status.HTTP_201_CREATED)
def create_booking(
    booking: schemas.BookingCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """Create a new booking"""
    # Validate service exists
    service = crud.get_service(db, booking.service_id)
    if not service:
        raise HTTPException(status_code=404, detail="Service not found")

    booking.start_time = _normalize_datetime(booking.start_time)
    booking.end_time = _normalize_datetime(booking.end_time)
    
    # Validate times
    if booking.start_time >= booking.end_time:
        raise HTTPException(status_code=400, detail="End time must be after start time")
    
    if booking.start_time < datetime.utcnow():
        raise HTTPException(status_code=400, detail="Cannot book in the past")
    
    # Check for overlapping bookings
    if crud.check_booking_overlap(db, booking.start_time, booking.end_time, booking.provider_id):
        raise HTTPException(status_code=409, detail="Time slot not available - overlapping booking exists")
    
    # Create booking
    return crud.create_booking(db, booking, current_user.id)


@app.get("/api/bookings", response_model=List[schemas.BookingResponse])
def list_bookings(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """Get bookings based on user role"""
    if current_user.role == "admin":
        return crud.get_all_bookings(db)
    elif current_user.role == "customer":
        return crud.get_bookings_by_customer(db, current_user.id)
    elif current_user.role == "provider":
        return crud.get_bookings_by_provider(db, current_user.id)
    return []


@app.get("/api/bookings/{booking_id}", response_model=schemas.BookingResponse)
def get_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """Get a specific booking"""
    booking = crud.get_booking(db, booking_id)
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    
    # Check access permissions
    if current_user.role == "customer" and booking.customer_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to view this booking")
    if current_user.role == "provider" and booking.provider_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to view this booking")
    
    return booking


@app.patch("/api/bookings/{booking_id}/status", response_model=schemas.BookingResponse)
def update_booking_status(
    booking_id: int,
    status_update: schemas.BookingStatusUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """Update booking status"""
    booking = crud.get_booking(db, booking_id)
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    
    # Authorization check
    if current_user.role == "customer" and booking.customer_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    if current_user.role == "provider" and booking.provider_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    # Update status
    updated_booking = crud.update_booking_status(db, booking_id, status_update.status)
    return updated_booking


@app.get("/api/bookings/check-availability/{provider_id}")
def check_availability(
    provider_id: int,
    start_time: datetime,
    end_time: datetime,
    db: Session = Depends(get_db)
):
    """Check if a time slot is available for a provider"""
    start_time = _normalize_datetime(start_time)
    end_time = _normalize_datetime(end_time)

    if start_time >= end_time:
        raise HTTPException(status_code=400, detail="Invalid time range")
    
    is_available = not crud.check_booking_overlap(db, start_time, end_time, provider_id)
    
    return {
        "available": is_available,
        "provider_id": provider_id,
        "start_time": start_time,
        "end_time": end_time
    }


# ==================== USER MANAGEMENT ENDPOINTS ====================

@app.get("/api/users/providers", response_model=List[schemas.UserResponse])
def list_providers(db: Session = Depends(get_db)):
    """Get all service providers"""
    return crud.get_users_by_role(db, "provider")


# Root endpoint
@app.get("/")
def root():
    return {
        "message": "Home Maintenance & Service Booking API",
        "version": "1.0.0",
        "endpoints": {
            "auth": "/api/auth/*",
            "services": "/api/services",
            "bookings": "/api/bookings",
            "docs": "/docs"
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
