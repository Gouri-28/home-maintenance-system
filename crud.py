from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from datetime import datetime
import models
import schemas
from auth import get_password_hash


# ==================== USER CRUD OPERATIONS ====================

def create_user(db: Session, user: schemas.UserCreate):
    """Create a new user with hashed password"""
    hashed_password = get_password_hash(user.password)
    db_user = models.User(
        username=user.username,
        email=user.email,
        password=hashed_password,
        role=user.role
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def get_user_by_id(db: Session, user_id: int):
    """Get user by ID"""
    return db.query(models.User).filter(models.User.id == user_id).first()


def get_user_by_email(db: Session, email: str):
    """Get user by email"""
    return db.query(models.User).filter(models.User.email == email).first()


def get_user_by_username(db: Session, username: str):
    """Get user by username"""
    return db.query(models.User).filter(models.User.username == username).first()


def get_users_by_role(db: Session, role: str):
    """Get all users with a specific role"""
    return db.query(models.User).filter(models.User.role == role).all()


# ==================== SERVICE CRUD OPERATIONS ====================

def create_service(db: Session, service: schemas.ServiceCreate):
    """Create a new service"""
    db_service = models.Service(
        name=service.name,
        description=service.description,
        price=service.price
    )
    db.add(db_service)
    db.commit()
    db.refresh(db_service)
    return db_service


def get_service(db: Session, service_id: int):
    """Get service by ID"""
    return db.query(models.Service).filter(models.Service.id == service_id).first()


def get_all_services(db: Session, skip: int = 0, limit: int = 100):
    """Get all services with pagination"""
    return db.query(models.Service).offset(skip).limit(limit).all()


def update_service(db: Session, service_id: int, service: schemas.ServiceUpdate):
    """Update a service"""
    db_service = db.query(models.Service).filter(models.Service.id == service_id).first()
    if not db_service:
        return None
    
    update_data = service.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_service, key, value)
    
    db.commit()
    db.refresh(db_service)
    return db_service


def delete_service(db: Session, service_id: int):
    """Delete a service"""
    db_service = db.query(models.Service).filter(models.Service.id == service_id).first()
    if not db_service:
        return False
    
    db.delete(db_service)
    db.commit()
    return True


# ==================== BOOKING CRUD OPERATIONS ====================

def create_booking(db: Session, booking: schemas.BookingCreate, customer_id: int):
    """Create a new booking"""
    db_booking = models.Booking(
        customer_id=customer_id,
        service_id=booking.service_id,
        provider_id=booking.provider_id,
        start_time=booking.start_time,
        end_time=booking.end_time,
        address=booking.address,
        notes=booking.notes,
        status=models.BookingStatus.BOOKED
    )
    db.add(db_booking)
    db.commit()
    db.refresh(db_booking)
    return db_booking


def get_booking(db: Session, booking_id: int):
    """Get booking by ID with relationships"""
    return db.query(models.Booking).filter(models.Booking.id == booking_id).first()


def get_all_bookings(db: Session, skip: int = 0, limit: int = 100):
    """Get all bookings (admin only)"""
    return db.query(models.Booking).offset(skip).limit(limit).all()


def get_bookings_by_customer(db: Session, customer_id: int):
    """Get all bookings for a specific customer"""
    return db.query(models.Booking).filter(models.Booking.customer_id == customer_id).all()


def get_bookings_by_provider(db: Session, provider_id: int):
    """Get all bookings for a specific provider"""
    return db.query(models.Booking).filter(models.Booking.provider_id == provider_id).all()


def update_booking_status(db: Session, booking_id: int, status: models.BookingStatus):
    """Update booking status"""
    db_booking = db.query(models.Booking).filter(models.Booking.id == booking_id).first()
    if not db_booking:
        return None
    
    db_booking.status = status
    db.commit()
    db.refresh(db_booking)
    return db_booking


def check_booking_overlap(db: Session, start_time: datetime, end_time: datetime, provider_id: int = None, exclude_booking_id: int = None):
    """
    Check if there's an overlapping booking for the given time slot.
    This is crucial for preventing double bookings.
    
    Logic: Two bookings overlap if:
    - New booking starts before existing ends AND new booking ends after existing starts
    """
    query = db.query(models.Booking).filter(
        and_(
            models.Booking.start_time < end_time,
            models.Booking.end_time > start_time,
            models.Booking.status.in_([models.BookingStatus.BOOKED, models.BookingStatus.IN_PROGRESS])
        )
    )
    
    # If provider_id is specified, check only that provider's bookings
    if provider_id:
        query = query.filter(models.Booking.provider_id == provider_id)
    
    # Exclude a specific booking (useful for updates)
    if exclude_booking_id:
        query = query.filter(models.Booking.id != exclude_booking_id)
    
    return query.first() is not None


def get_bookings_by_date_range(db: Session, start_date: datetime, end_date: datetime):
    """Get all bookings within a date range"""
    return db.query(models.Booking).filter(
        and_(
            models.Booking.start_time >= start_date,
            models.Booking.start_time <= end_date
        )
    ).all()
